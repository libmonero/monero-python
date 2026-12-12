/**
 * Copyright (c) Libmonero
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in all
 * copies or substantial portions of the Software.
 *
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 * OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 * SOFTWARE.
 *
 * Parts of this file are originally copyright (c) 2025-2026 woodser
 *
 * Parts of this file are originally copyright (c) 2014-2019, The Monero Project
 *
 * Redistribution and use in source and binary forms, with or without modification, are
 * permitted provided that the following conditions are met:
 *
 * All rights reserved.
 *
 * 1. Redistributions of source code must retain the above copyright notice, this list of
 *    conditions and the following disclaimer.
 *
 * 2. Redistributions in binary form must reproduce the above copyright notice, this list
 *    of conditions and the following disclaimer in the documentation and/or other
 *    materials provided with the distribution.
 *
 * 3. Neither the name of the copyright holder nor the names of its contributors may be
 *    used to endorse or promote products derived from this software without specific
 *    prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY
 * EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF
 * MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL
 * THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
 * SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
 * PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
 * INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT,
 * STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF
 * THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
 *
 * Parts of this file are originally copyright (c) 2012-2013 The Cryptonote developers
 */
#pragma once

// The sorts and the comparisons of the txs, the transfers and the outputs of a wallet.
//
// The comparators of monero-cpp (monero_tx_height_comparator and the ones that use it) are not a strict weak order: for two txs of different
// blocks at the same height each one is less than the other, because a tx is looked for in its own block only. std::sort with such a
// comparator runs out of the vector and ends the process. And they dereference what a transfer or an output of python may not have yet: the
// tx, its key image. The sorts here give each element a key, which is an order, and the comparisons refuse what they cannot compare.
#include "py_monero_helpers.h"

#include <algorithm>
#include <tuple>
#include <unordered_map>

namespace py_sorting {

// where a tx goes: the confirmed ones by height first, the unconfirmed ones after them in the order that they had
struct tx_key {
  bool unconfirmed;
  uint64_t height;
  size_t block_rank;   // the order in which the blocks were met, so that the txs of a block stay together
  size_t position;     // the place of the tx in the txs of its block, which is the order that the comparator of monero-cpp means

  bool operator<(const tx_key& other) const {
    return std::tie(unconfirmed, height, block_rank, position) < std::tie(other.unconfirmed, other.height, other.block_rank, other.position);
  }
};

// the keys of the txs of a sort. The ranks and the positions come from the blocks of the txs that are sorted
class tx_keys {
public:
  tx_key key(const monero_tx* tx) {
    if (tx == nullptr) throw monero_error("A tx to sort by height is null");
    boost::optional<uint64_t> height = tx->get_height();
    if (height == boost::none) return {true, 0, 0, 0};
    const monero_block* block = tx->m_block.get();
    if (block == nullptr) return {false, *height, 0, 0};
    size_t rank = m_ranks.emplace(block, m_ranks.size()).first->second;
    auto positions = m_positions.find(block);
    if (positions == m_positions.end()) {
      positions = m_positions.emplace(block, std::unordered_map<const monero_tx*, size_t>()).first;
      for (size_t i = 0; i < block->m_txs.size(); i++) positions->second.emplace(block->m_txs[i].get(), i);
    }
    auto position = positions->second.find(tx);
    // a tx that its block does not have has no place in it: it goes after the ones that have one, in its own order
    return {false, *height, rank, position == positions->second.end() ? SIZE_MAX : position->second};
  }

private:
  std::unordered_map<const monero_block*, size_t> m_ranks;
  std::unordered_map<const monero_block*, std::unordered_map<const monero_tx*, size_t>> m_positions;
};

// sorts the items by the key of each, keeping the order of the ones that have an equal key
template <typename Vector, typename Key>
void sort_by_key(Vector& items, const std::vector<Key>& keys) {
  std::vector<size_t> order(items.size());
  for (size_t i = 0; i < order.size(); i++) order[i] = i;
  std::stable_sort(order.begin(), order.end(), [&keys](size_t a, size_t b) { return keys[a] < keys[b]; });
  Vector sorted;
  sorted.reserve(items.size());
  for (size_t i : order) sorted.push_back(items[i]);
  items = std::move(sorted);
}

// the txs by height, like monero_tx_height_comparator
template <typename Vector>
void sort_txs(Vector& txs) {
  tx_keys keys;
  std::vector<tx_key> sort_keys;
  sort_keys.reserve(txs.size());
  for (const auto& tx : txs) sort_keys.push_back(keys.key(tx.get()));
  sort_by_key(txs, sort_keys);
}

// the incoming transfers by the height of their tx, and then by account and subaddress, like monero_incoming_transfer_comparator
template <typename Vector>
void sort_incoming_transfers(Vector& transfers) {
  tx_keys keys;
  std::vector<std::tuple<tx_key, uint32_t, uint32_t>> sort_keys;
  sort_keys.reserve(transfers.size());
  for (const auto& transfer : transfers) {
    if (!transfer) throw monero_error("A transfer to sort is null");
    if (transfer->m_account_index == boost::none || transfer->m_subaddress_index == boost::none) {
      throw monero_error("A transfer to sort has no account index or subaddress index");
    }
    sort_keys.emplace_back(keys.key(transfer->m_tx.get()), *transfer->m_account_index, *transfer->m_subaddress_index);
  }
  sort_by_key(transfers, sort_keys);
}

// What the comparators of the transfers and of the outputs dereference when they compare two of them. They read the tx of each, and the
// key image of an output only when everything before it is equal, so that is when it is asked for: the pairs that monero-cpp can compare
// stay as they were, and the ones that would end the process are an error. What is an optional there already throws when it is empty.
inline void require_txs(const monero_tx* tx1, const monero_tx* tx2, const char* what) {
  if (tx1 == nullptr || tx2 == nullptr) throw monero_error(std::string("The ") + what + " has no tx to compare by height");
}

inline void require_comparable(const monero_incoming_transfer& t1, const monero_incoming_transfer& t2) {
  require_txs(t1.m_tx.get(), t2.m_tx.get(), "transfer");
}

inline void require_comparable(const monero_output_wallet& o1, const monero_output_wallet& o2) {
  require_txs(o1.m_tx.get(), o2.m_tx.get(), "output");
  monero_tx_height_comparator tx_comp;
  if (tx_comp(o1.m_tx, o2.m_tx) || tx_comp(o2.m_tx, o1.m_tx)) return;
  // the indices are read with value(): an empty one is an error before the key image
  if (o1.m_account_index == boost::none || o2.m_account_index == boost::none || *o1.m_account_index != *o2.m_account_index) return;
  if (o1.m_subaddress_index == boost::none || o2.m_subaddress_index == boost::none || *o1.m_subaddress_index != *o2.m_subaddress_index) return;
  if (o1.m_index == boost::none || o2.m_index == boost::none || *o1.m_index != *o2.m_index) return;
  for (const monero_output_wallet* output : {&o1, &o2}) {
    if (!output->m_key_image || output->m_key_image->m_hex == boost::none) throw monero_error("The output has no key image to compare");
  }
}

}  // namespace py_sorting
