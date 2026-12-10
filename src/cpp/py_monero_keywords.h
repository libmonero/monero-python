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

#include <tuple>
#include <type_traits>
#include "py_monero_helpers.h"

// the argument of a keyword: when it is not given, the member keeps the value that the empty constructor gives it
template <typename Member>
struct keyword_value {
  using type = boost::optional<Member>;
  static void assign(Member& member, const type& value) {
    if (value != boost::none) member = *value;
  }
};

template <typename Value>
struct keyword_value<boost::optional<Value>> {
  using type = boost::optional<Value>;
  static void assign(boost::optional<Value>& member, const type& value) {
    // a keyword that is not given keeps the value of the object that is copied
    if (value != boost::none) member = value;
  }
};

// a keyword of the constructor of a data class, and the member that it sets, which can be one of a base class
template <typename Class, typename Member>
struct keyword_field {
  using type = typename keyword_value<Member>::type;
  const char* name;
  Member Class::* member;

  template <typename Object>
  void assign(const std::shared_ptr<Object>& object, const type& value) const {
    keyword_value<Member>::assign((*object).*member, value);
  }
};

// a keyword of an attribute that has a setter of its own, as the ones of the queries, which refer back to the query that has them
template <typename Class, typename Value>
struct keyword_setter {
  using type = boost::optional<Value>;
  const char* name;
  void (*set)(const std::shared_ptr<Class>&, const Value&);

  template <typename Object>
  void assign(const std::shared_ptr<Object>& object, const type& value) const {
    if (value != boost::none) set(object, *value);
  }
};

template <typename Class, typename Member>
keyword_field<Class, Member> keyword(const char* name, Member Class::* member) {
  return {name, member};
}

template <typename Class, typename Value>
keyword_setter<Class, Value> keyword(const char* name, void (*set)(const std::shared_ptr<Class>&, const Value&)) {
  return {name, set};
}

// the constructor of a data class from keywords only, all of them optional, which also is the empty one. It has to be the only
// constructor of its class: among overloads, pybind11 converts the arguments of a call, as a list to a vector, only for the ones
// that have positional parameters (pybind11.h, the second pass of the dispatcher). Created is the class to make for an abstract one
template <typename Created = void, typename PyClass, typename... Keywords>
void def_keyword_init(PyClass& cls, const Keywords&... keywords) {
  using Class = typename PyClass::type;
  using Object = std::conditional_t<std::is_void<Created>::value, Class, Created>;
  cls.def(py::init([keywords...](const typename Keywords::type&... values) {
    std::shared_ptr<Class> object = std::make_shared<Object>();
    (keywords.assign(object, values), ...);
    return object;
  }), py::kw_only(), (py::arg(keywords.name) = py::none())...);
}

// the same, with the keywords in a tuple, as the ones that the classes that derive from another one share with it
template <typename Created = void, typename PyClass, typename... Keywords>
void def_keyword_init(PyClass& cls, const std::tuple<Keywords...>& keywords) {
  std::apply([&cls](const Keywords&... keyword) { def_keyword_init<Created>(cls, keyword...); }, keywords);
}

// as def_keyword_init, for a class that also copies another object of it, whose attributes the keywords replace
template <typename PyClass, typename Class, typename... Members>
void def_copy_keyword_init(PyClass& cls, const keyword_field<Class, Members>&... fields) {
  cls.def(py::init([fields...](const boost::optional<std::shared_ptr<Class>>& config, const typename keyword_value<Members>::type&... values) {
    bool copy = config != boost::none && config.get() != nullptr;
    auto object = copy ? std::make_shared<Class>(*config.get()) : std::make_shared<Class>();
    (keyword_value<Members>::assign((*object).*(fields.member), values), ...);
    return object;
  }), py::arg("config") = py::none(), py::kw_only(), (py::arg(fields.name) = py::none())..., py::keep_alive<1, 2>());
}

// The keywords of the classes of the model of the daemon, which are the ones that the classes of the wallet derive from. The ones of the
// classes of the wallet are in its source.

// The keywords of the classes that others derive from, each one declared once.

inline auto monero_rpc_payment_info_keywords() {
  return std::make_tuple(
    keyword("credits", &monero_rpc_payment_info::m_credits),
    keyword("top_block_hash", &monero_rpc_payment_info::m_top_block_hash));
}

inline auto monero_tx_keywords() {
  return std::make_tuple(
    keyword("hash", &monero_tx::m_hash),
    keyword("version", &monero_tx::m_version),
    keyword("is_miner_tx", &monero_tx::m_is_miner_tx),
    keyword("payment_id", &monero_tx::m_payment_id),
    keyword("fee", &monero_tx::m_fee),
    keyword("ring_size", &monero_tx::m_ring_size),
    keyword("relay", &monero_tx::m_relay),
    keyword("is_relayed", &monero_tx::m_is_relayed),
    keyword("is_confirmed", &monero_tx::m_is_confirmed),
    keyword("in_tx_pool", &monero_tx::m_in_tx_pool),
    keyword("is_locked", &monero_tx::m_is_locked),
    keyword("num_confirmations", &monero_tx::m_num_confirmations),
    keyword("unlock_time", &monero_tx::m_unlock_time),
    keyword("last_relayed_timestamp", &monero_tx::m_last_relayed_timestamp),
    keyword("received_timestamp", &monero_tx::m_received_timestamp),
    keyword("is_double_spend_seen", &monero_tx::m_is_double_spend_seen),
    keyword("key", &monero_tx::m_key),
    keyword("full_hex", &monero_tx::m_full_hex),
    keyword("pruned_hex", &monero_tx::m_pruned_hex),
    keyword("prunable_hex", &monero_tx::m_prunable_hex),
    keyword("prunable_hash", &monero_tx::m_prunable_hash),
    keyword("size", &monero_tx::m_size),
    keyword("weight", &monero_tx::m_weight),
    keyword("inputs", &monero_tx::m_inputs),
    keyword("outputs", &monero_tx::m_outputs),
    keyword("output_indices", &monero_tx::m_output_indices),
    keyword("metadata", &monero_tx::m_metadata),
    keyword("common_tx_sets", &monero_tx::m_common_tx_sets),
    keyword("extra", &monero_tx::m_extra),
    keyword("rct_signatures", &monero_tx::m_rct_signatures),
    keyword("rct_sig_prunable", &monero_tx::m_rct_sig_prunable),
    keyword("is_kept_by_block", &monero_tx::m_is_kept_by_block),
    keyword("is_failed", &monero_tx::m_is_failed),
    keyword("last_failed_height", &monero_tx::m_last_failed_height),
    keyword("last_failed_hash", &monero_tx::m_last_failed_hash),
    keyword("max_used_block_height", &monero_tx::m_max_used_block_height),
    keyword("max_used_block_hash", &monero_tx::m_max_used_block_hash),
    keyword("signatures", &monero_tx::m_signatures));
}

inline auto monero_daemon_update_check_result_keywords() {
  return std::make_tuple(
    keyword("is_update_available", &monero_daemon_update_check_result::m_is_update_available),
    keyword("version", &monero_daemon_update_check_result::m_version),
    keyword("hash", &monero_daemon_update_check_result::m_hash),
    keyword("auto_uri", &monero_daemon_update_check_result::m_auto_uri),
    keyword("user_uri", &monero_daemon_update_check_result::m_user_uri));
}

inline auto monero_block_header_keywords() {
  return std::make_tuple(
    keyword("hash", &monero_block_header::m_hash),
    keyword("height", &monero_block_header::m_height),
    keyword("timestamp", &monero_block_header::m_timestamp),
    keyword("size", &monero_block_header::m_size),
    keyword("weight", &monero_block_header::m_weight),
    keyword("long_term_weight", &monero_block_header::m_long_term_weight),
    keyword("depth", &monero_block_header::m_depth),
    keyword("difficulty_high", &monero_block_header::m_difficulty_high),
    keyword("difficulty_low", &monero_block_header::m_difficulty_low),
    keyword("cumulative_difficulty_high", &monero_block_header::m_cumulative_difficulty_high),
    keyword("cumulative_difficulty_low", &monero_block_header::m_cumulative_difficulty_low),
    keyword("major_version", &monero_block_header::m_major_version),
    keyword("minor_version", &monero_block_header::m_minor_version),
    keyword("nonce", &monero_block_header::m_nonce),
    keyword("miner_tx_hash", &monero_block_header::m_miner_tx_hash),
    keyword("num_txs", &monero_block_header::m_num_txs),
    keyword("orphan_status", &monero_block_header::m_orphan_status),
    keyword("prev_hash", &monero_block_header::m_prev_hash),
    keyword("reward", &monero_block_header::m_reward),
    keyword("pow_hash", &monero_block_header::m_pow_hash));
}

inline auto monero_output_keywords() {
  return std::make_tuple(
    keyword("key_image", &monero_output::m_key_image),
    keyword("amount", &monero_output::m_amount),
    keyword("index", &monero_output::m_index),
    keyword("stealth_public_key", &monero_output::m_stealth_public_key),
    keyword("mask", &monero_output::m_mask),
    keyword("ring_output_indices", &monero_output::m_ring_output_indices));
}
