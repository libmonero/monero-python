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

// What a merge needs of the objects that it merges.
//
// merge() of monero-cpp assumes a graph of objects that are consistent with each other: it dereferences the tx of an output or of a transfer
// that it matches, the key images of the inputs that it compares, the key image or the stealth public key of the outputs, and it casts the
// objects that it merges to the class of the first one. An object that python builds by hand can break any of these (an output with no tx, an
// input with no key image, a tx of a block that is not the block that has it), and then the merge dereferences null or recurses until the
// stack ends: the process ends with a segmentation fault.
//
// The check here follows the same steps as monero_tx::merge, monero_block::merge, monero_output::merge and monero_transfer::merge on a
// shadow of the few fields that they read (which tx an output has, its key image, which block a tx has, the lists that grow), without changing
// anything, and it refuses with a monero_error the merge that would dereference what is not there, merge what is not of the same class, or not
// finish. A merge that monero-cpp can do is let through, as it was.
#include "py_monero_helpers.h"

#include <string>
#include <unordered_map>
#include <vector>

namespace py_merge {

class checker {
public:
  void merge(const monero_tx* self, const monero_tx* other) { merge_tx(self, other); }
  void merge(const monero_block* self, const monero_block* other) { merge_block(self, other); }
  void merge(const monero_output* self, const monero_output* other) { merge_output(self, other); }
  void merge(const monero_transfer* self, const monero_transfer* other) { merge_transfer(self, other); }

private:
  // the longest chain of merges inside merges, and the most steps: a graph that goes round in circles ends with an error
  static constexpr int max_depth = 64;
  static constexpr size_t max_steps = 2000000;

  struct output_shadow {
    const monero_tx* tx;
    bool has_key_image;
    boost::optional<std::string> hex;
    boost::optional<std::string> stealth;
  };

  struct tx_shadow {
    const monero_block* block;
    boost::optional<std::string> hash;
    std::vector<const monero_output*> inputs;
    std::vector<const monero_output*> outputs;
    std::vector<const monero_incoming_transfer*> incoming;
    const monero_transfer* outgoing;
  };

  struct block_shadow {
    std::vector<const monero_tx*> txs;
    const monero_tx* miner_tx;
  };

  std::unordered_map<const monero_output*, output_shadow> m_outputs;
  std::unordered_map<const monero_tx*, tx_shadow> m_txs;
  std::unordered_map<const monero_block*, block_shadow> m_blocks;
  std::unordered_map<const monero_transfer*, const monero_tx*> m_transfer_txs;
  int m_depth = 0;
  size_t m_steps = 0;

  struct depth_guard {
    checker& c;
    explicit depth_guard(checker& checker) : c(checker) {
      if (++c.m_depth > max_depth || ++c.m_steps > max_steps) throw monero_error("Cannot merge: the objects refer to each other in a circle");
    }
    ~depth_guard() { --c.m_depth; }
  };

  // monero-cpp casts what it merges to the class of the one that merges: a wallet tx with a tx that is not of a wallet reads what is not there
  static void require_same_class(bool self_is, bool other_is, const char* what) {
    if (self_is && !other_is) throw monero_error(std::string("Cannot merge: the ") + what + " are not of the same class");
  }

  output_shadow& output(const monero_output* o) {
    auto found = m_outputs.find(o);
    if (found != m_outputs.end()) return found->second;
    output_shadow shadow{o->m_tx.get(), o->m_key_image != nullptr, boost::none, o->m_stealth_public_key};
    if (o->m_key_image != nullptr) shadow.hex = o->m_key_image->m_hex;
    return m_outputs.emplace(o, std::move(shadow)).first->second;
  }

  tx_shadow& tx(const monero_tx* t) {
    auto found = m_txs.find(t);
    if (found != m_txs.end()) return found->second;
    tx_shadow shadow;
    shadow.block = t->m_block.get();
    shadow.hash = t->m_hash;
    for (const auto& input : t->m_inputs) shadow.inputs.push_back(input.get());
    for (const auto& out : t->m_outputs) shadow.outputs.push_back(out.get());
    shadow.outgoing = nullptr;
    if (const auto* wallet_tx = dynamic_cast<const monero_tx_wallet*>(t)) {
      for (const auto& transfer : wallet_tx->m_incoming_transfers) shadow.incoming.push_back(transfer.get());
      shadow.outgoing = wallet_tx->m_outgoing_transfer.get();
    }
    return m_txs.emplace(t, std::move(shadow)).first->second;
  }

  block_shadow& block(const monero_block* b) {
    auto found = m_blocks.find(b);
    if (found != m_blocks.end()) return found->second;
    block_shadow shadow;
    for (const auto& t : b->m_txs) shadow.txs.push_back(t.get());
    shadow.miner_tx = b->m_miner_tx.get();
    return m_blocks.emplace(b, std::move(shadow)).first->second;
  }

  const monero_tx* transfer_tx(const monero_transfer* t) {
    auto found = m_transfer_txs.find(t);
    if (found != m_transfer_txs.end()) return found->second;
    return t->m_tx.get();
  }

  void merge_block(const monero_block* self, const monero_block* other) {
    if (self == other) return;
    depth_guard guard(*this);
    block_shadow& a = block(self);
    block_shadow& b = block(other);

    // the miner tx
    if (a.miner_tx == nullptr) a.miner_tx = b.miner_tx;
    if (b.miner_tx != nullptr) {
      tx(b.miner_tx).block = self;
      merge_tx(a.miner_tx, b.miner_tx);
    }

    // the other txs, in the vector of the other block as it is when each is taken
    const std::vector<const monero_tx*> others = block(other).txs;
    for (const monero_tx* other_tx : others) {
      tx(other_tx).block = self;
      bool merged = false;
      const std::vector<const monero_tx*> mine = block(self).txs;
      for (const monero_tx* a_tx : mine) {
        const tx_shadow& x = tx(a_tx);
        const tx_shadow& y = tx(other_tx);
        if (a_tx == other_tx || (x.hash != boost::none && y.hash != boost::none && *x.hash == *y.hash)) {
          merge_tx(a_tx, other_tx);
          merged = true;
          break;
        }
      }
      if (!merged) block(self).txs.push_back(other_tx);
    }
  }

  void merge_tx(const monero_tx* self, const monero_tx* other) {
    if (self == other) return;
    depth_guard guard(*this);
    const auto* self_wallet = dynamic_cast<const monero_tx_wallet*>(self);
    const auto* other_wallet = dynamic_cast<const monero_tx_wallet*>(other);
    require_same_class(self_wallet != nullptr, other_wallet != nullptr, "txs");

    merge_tx_fields(self, other);

    // monero_tx_wallet::merge goes on with the transfers, also when the block of the tx was merged instead of its fields
    if (self_wallet == nullptr) return;
    const std::vector<const monero_incoming_transfer*> incoming = tx(other).incoming;
    for (const monero_incoming_transfer* transfer : incoming) {
      m_transfer_txs[transfer] = self;
      bool merged = false;
      const std::vector<const monero_incoming_transfer*> mine = tx(self).incoming;
      for (const monero_incoming_transfer* a_transfer : mine) {
        if (a_transfer == transfer ||
            (a_transfer->m_account_index != boost::none && transfer->m_account_index != boost::none &&
             a_transfer->m_subaddress_index != boost::none && transfer->m_subaddress_index != boost::none &&
             *a_transfer->m_account_index == *transfer->m_account_index && *a_transfer->m_subaddress_index == *transfer->m_subaddress_index)) {
          merge_transfer(a_transfer, transfer);
          merged = true;
          break;
        }
      }
      if (!merged) tx(self).incoming.push_back(transfer);
    }
    const monero_transfer* other_outgoing = tx(other).outgoing;
    if (other_outgoing != nullptr) {
      m_transfer_txs[other_outgoing] = self;
      if (tx(self).outgoing == nullptr) tx(self).outgoing = other_outgoing;
      else merge_transfer(tx(self).outgoing, other_outgoing);
    }
  }

  // monero_tx::merge
  void merge_tx_fields(const monero_tx* self, const monero_tx* other) {
    // the blocks, if they are different
    {
      tx_shadow& s = tx(self);
      const tx_shadow& o = tx(other);
      if (s.block != o.block) {
        if (s.block == nullptr) {
          s.block = o.block;
          // the block takes this tx where it had the other one
          for (const monero_tx*& t : block(s.block).txs) if (t == other) t = self;
        } else if (o.block != nullptr) {
          merge_block(s.block, o.block);  // it comes back to merging the txs
          return;
        }
      }
    }
    {
      tx_shadow& s = tx(self);
      const tx_shadow& o = tx(other);
      if (s.hash == boost::none) s.hash = o.hash;
    }

    // the inputs: they are compared by key image, which both need
    const std::vector<const monero_output*> other_inputs = tx(other).inputs;
    for (const monero_output* merger : other_inputs) {
      bool merged = false;
      output(merger).tx = self;
      const std::vector<const monero_output*> mine = tx(self).inputs;
      for (const monero_output* mergee : mine) {
        const output_shadow& x = output(mergee);
        const output_shadow& y = output(merger);
        if (!x.has_key_image || !y.has_key_image) throw monero_error("Cannot merge: an input has no key image to compare");
        if (x.hex == y.hex) {
          merge_output(mergee, merger);
          merged = true;
          break;
        }
      }
      if (!merged) tx(self).inputs.push_back(merger);
    }

    // the outputs: by key image if the output that comes in has one, or by stealth public key
    const std::vector<const monero_output*> other_outputs = tx(other).outputs;
    if (!other_outputs.empty()) {
      for (const monero_output* out : other_outputs) output(out).tx = self;
      if (tx(self).outputs.empty()) {
        tx(self).outputs = other_outputs;
      } else {
        for (const monero_output* merger : other_outputs) {
          bool merged = false;
          output(merger).tx = self;
          const std::vector<const monero_output*> mine = tx(self).outputs;
          for (const monero_output* mergee : mine) {
            const output_shadow& x = output(mergee);
            const output_shadow& y = output(merger);
            bool equal = false;
            if (y.has_key_image) {
              if (!x.has_key_image) throw monero_error("Cannot merge: an output has no key image to compare");
              equal = x.hex == y.hex;
            }
            // monero-cpp reads the stealth public key of the output that is there without looking if it has one: an output that has none is
            // an optional that was zeroed when it was made, and compares as an empty string, so it is not equal. That is what it does, and
            // the merges of an output that has no stealth public key with one that has it are done as they were
            if (!equal && y.stealth != boost::none && x.stealth != boost::none) equal = *x.stealth == *y.stealth;
            if (equal) {
              merge_output(mergee, merger);
              merged = true;
              break;
            }
          }
          if (!merged) tx(self).outputs.push_back(merger);
        }
      }
    }
  }

  void merge_output(const monero_output* self, const monero_output* other) {
    if (self == other) return;
    depth_guard guard(*this);
    require_same_class(dynamic_cast<const monero_output_wallet*>(self) != nullptr, dynamic_cast<const monero_output_wallet*>(other) != nullptr, "outputs");
    output_shadow& s = output(self);
    const output_shadow o = output(other);

    // the outputs of different txs merge their txs, which comes back to merging the outputs
    if (s.tx != o.tx) {
      if (s.tx == nullptr || o.tx == nullptr) throw monero_error("Cannot merge: an output has no tx");
      merge_tx(s.tx, o.tx);
      return;
    }

    // the fields
    if (!s.has_key_image) {
      s.has_key_image = o.has_key_image;
      s.hex = o.hex;
    } else if (o.has_key_image) {
      if (s.hex == boost::none) s.hex = o.hex;
    }
    if (s.stealth == boost::none) s.stealth = o.stealth;
  }

  void merge_transfer(const monero_transfer* self, const monero_transfer* other) {
    if (self == other) return;
    depth_guard guard(*this);
    require_same_class(dynamic_cast<const monero_incoming_transfer*>(self) != nullptr, dynamic_cast<const monero_incoming_transfer*>(other) != nullptr, "transfers");
    require_same_class(dynamic_cast<const monero_outgoing_transfer*>(self) != nullptr, dynamic_cast<const monero_outgoing_transfer*>(other) != nullptr, "transfers");
    const monero_tx* self_tx = transfer_tx(self);
    const monero_tx* other_tx = transfer_tx(other);
    if (self_tx != other_tx) {
      if (self_tx == nullptr || other_tx == nullptr) throw monero_error("Cannot merge: a transfer has no tx");
      merge_tx(self_tx, other_tx);
    }
  }
};

// refuses the merge that monero-cpp could not do
inline void require_mergeable(const monero_tx* self, const monero_tx* other) { checker().merge(self, other); }
inline void require_mergeable(const monero_block* self, const monero_block* other) { checker().merge(self, other); }
inline void require_mergeable(const monero_output* self, const monero_output* other) { checker().merge(self, other); }
inline void require_mergeable(const monero_transfer* self, const monero_transfer* other) { checker().merge(self, other); }

}  // namespace py_merge
