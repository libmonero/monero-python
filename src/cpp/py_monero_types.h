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

// Opaque STL container bindings must be declared before any translation unit
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <pybind11/stl_bind.h>
#include <cstdint>
#include <vector>

using VectorInt = std::vector<int>;
using VectorUint8 = std::vector<uint8_t>;
using VectorUint32 = std::vector<uint32_t>;
using VectorUint64 = std::vector<uint64_t>;

PYBIND11_MAKE_OPAQUE(VectorInt);
PYBIND11_MAKE_OPAQUE(VectorUint8);
PYBIND11_MAKE_OPAQUE(VectorUint32);
PYBIND11_MAKE_OPAQUE(VectorUint64);

#include "common/monero_error.h"
#include "daemon/py_monero_daemon.h"
#include "daemon/monero_daemon_rpc.h"
#include "wallet/py_monero_wallet.h"
#include "wallet/monero_wallet_rpc.h"
#include "wallet/monero_wallet_keys.h"
#include "wallet/monero_wallet_full.h"
#include "utils/py_monero_utils.h"

// The destructor of a daemon or of a wallet waits for the thread of its poller to finish, and that thread can be calling a listener of
// python, which needs the GIL. A python object is destroyed with the GIL, so the destructor and the thread waited for each wait for the other
// one and the process stays stuck. The holders of these objects release the GIL to delete them.
struct gil_free_delete {
  template <class T>
  void operator()(T* ptr) const {
    // the GIL is not held when the last reference is dropped by a thread of c++
    if (PyGILState_Check()) {
      py::gil_scoped_release release;
      delete ptr;
    } else {
      delete ptr;
    }
  }
};

template <class T>
std::shared_ptr<T> make_gil_free_holder(T* ptr) {
  return std::shared_ptr<T>(ptr, gil_free_delete());
}

#define MONERO_CATCH_AND_RETHROW(expr)         \
  try {                                        \
    return expr;                               \
  } catch (const monero_error&) {              \
    throw;                                     \
  } catch (const std::exception& e) {          \
    throw monero_error(e.what());              \
  }

using VectorString = std::vector<std::string>;

using VectorMoneroOutgoingTransfer = std::vector<std::shared_ptr<monero_outgoing_transfer>>;
using VectorMoneroIncomingTransfer = std::vector<std::shared_ptr<monero_incoming_transfer>>;
using VectorMoneroTx = std::vector<std::shared_ptr<monero_tx>>;
using VectorMoneroTxWallet = std::vector<std::shared_ptr<monero_tx_wallet>>;
using VectorMoneroSubaddress = std::vector<monero_subaddress>;
using VectorMoneroDestination = std::vector<std::shared_ptr<monero_destination>>;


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

// the keywords of the classes that others derive from, each one declared once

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

inline auto monero_check_keywords() {
  return std::make_tuple(
    keyword("is_good", &monero_check::m_is_good));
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

inline auto monero_transfer_keywords() {
  return std::make_tuple(
    keyword("account_index", &monero_transfer::m_account_index),
    keyword("amount", &monero_transfer::m_amount));
}

inline auto monero_output_wallet_keywords() {
  return std::tuple_cat(monero_output_keywords(), std::make_tuple(
    keyword("account_index", &monero_output_wallet::m_account_index),
    keyword("subaddress_index", &monero_output_wallet::m_subaddress_index),
    keyword("is_spent", &monero_output_wallet::m_is_spent),
    keyword("is_frozen", &monero_output_wallet::m_is_frozen)));
}

inline auto monero_tx_wallet_keywords() {
  return std::tuple_cat(monero_tx_keywords(), std::make_tuple(
    keyword("is_incoming", &monero_tx_wallet::m_is_incoming),
    keyword("is_outgoing", &monero_tx_wallet::m_is_outgoing),
    keyword("incoming_transfers", &monero_tx_wallet::m_incoming_transfers),
    keyword("outgoing_transfer", &monero_tx_wallet::m_outgoing_transfer),
    keyword("note", &monero_tx_wallet::m_note),
    keyword("input_sum", &monero_tx_wallet::m_input_sum),
    keyword("output_sum", &monero_tx_wallet::m_output_sum),
    keyword("change_address", &monero_tx_wallet::m_change_address),
    keyword("change_amount", &monero_tx_wallet::m_change_amount),
    keyword("num_dummy_outputs", &monero_tx_wallet::m_num_dummy_outputs),
    keyword("extra_hex", &monero_tx_wallet::m_extra_hex)));
}

/**
 * Holds every pybind11 type handle that must be registered before any
 * method is bound, so classes can reference each other (as base classes
 * or in method signatures) no matter which translation unit ultimately
 * defines their methods. Construction order matches base-before-derived
 * registration order and must not be reordered.
 */
struct PyMoneroTypes {
  py::class_<serializable_struct, std::shared_ptr<serializable_struct>> py_serializable_struct;
  py::class_<monero_rpc_payment_info, serializable_struct, std::shared_ptr<monero_rpc_payment_info>> py_monero_rpc_payment_info;
  py::class_<monero_rpc_connection, serializable_struct, std::shared_ptr<monero_rpc_connection>> py_monero_rpc_connection;

  py::class_<monero_zmq_publication, std::shared_ptr<monero_zmq_publication>> py_monero_zmq_publication;
  py::class_<monero_zmq_subscriber, std::shared_ptr<monero_zmq_subscriber>> py_monero_zmq_subscriber;
  py::class_<ssl_options, serializable_struct, std::shared_ptr<ssl_options>> py_monero_ssl_options;
  py::class_<monero_version, serializable_struct, std::shared_ptr<monero_version>> py_monero_version;
  py::class_<monero_block_header, serializable_struct, std::shared_ptr<monero_block_header>> py_monero_block_header;
  py::class_<monero_block, monero_block_header, std::shared_ptr<monero_block>> py_monero_block;
  py::class_<monero_tx, serializable_struct, std::shared_ptr<monero_tx>> py_monero_tx;
  py::class_<monero_key_image, serializable_struct, std::shared_ptr<monero_key_image>> py_monero_key_image;
  py::class_<monero_output, serializable_struct, std::shared_ptr<monero_output>> py_monero_output;
  py::class_<monero_wallet_config, serializable_struct, std::shared_ptr<monero_wallet_config>> py_monero_wallet_config;
  py::class_<monero_subaddress, serializable_struct, std::shared_ptr<monero_subaddress>> py_monero_subaddress;
  py::class_<monero_sync_result, serializable_struct, std::shared_ptr<monero_sync_result>> py_monero_sync_result;
  py::class_<monero_account, serializable_struct, std::shared_ptr<monero_account>> py_monero_account;
  py::class_<monero_account_tag, serializable_struct, std::shared_ptr<monero_account_tag>> py_monero_account_tag;
  py::class_<monero_destination, serializable_struct, std::shared_ptr<monero_destination>> py_monero_destination;
  py::class_<monero_transfer, serializable_struct, PyMoneroTransfer, std::shared_ptr<monero_transfer>> py_monero_transfer;
  py::class_<monero_incoming_transfer, monero_transfer, std::shared_ptr<monero_incoming_transfer>> py_monero_incoming_transfer;
  py::class_<monero_outgoing_transfer, monero_transfer, std::shared_ptr<monero_outgoing_transfer>> py_monero_outgoing_transfer;
  py::class_<monero_transfer_query, monero_transfer, std::shared_ptr<monero_transfer_query>> py_monero_transfer_query;
  py::class_<monero_output_wallet, monero_output, std::shared_ptr<monero_output_wallet>> py_monero_output_wallet;
  py::class_<monero_output_query, monero_output_wallet, std::shared_ptr<monero_output_query>> py_monero_output_query;
  py::class_<monero_tx_wallet, monero_tx, std::shared_ptr<monero_tx_wallet>> py_monero_tx_wallet;
  py::class_<monero_tx_query, monero_tx_wallet, std::shared_ptr<monero_tx_query>> py_monero_tx_query;
  py::class_<monero_tx_set, serializable_struct, std::shared_ptr<monero_tx_set>> py_monero_tx_set;
  py::class_<monero_integrated_address,  serializable_struct, std::shared_ptr<monero_integrated_address>> py_monero_integrated_address;
  py::class_<monero_decoded_address, serializable_struct, std::shared_ptr<monero_decoded_address>> py_monero_decoded_address;
  py::class_<monero_tx_config, serializable_struct, std::shared_ptr<monero_tx_config>> py_monero_tx_config;
  py::class_<monero_key_image_export_result, serializable_struct, std::shared_ptr<monero_key_image_export_result>> py_monero_key_image_export_result;
  py::class_<monero_key_image_import_result, serializable_struct, std::shared_ptr<monero_key_image_import_result>> py_monero_key_image_import_result;
  py::class_<monero_message_signature_result,  serializable_struct, std::shared_ptr<monero_message_signature_result>> py_monero_message_signature_result;
  py::class_<monero_check,  serializable_struct, std::shared_ptr<monero_check>> py_monero_check;
  py::class_<monero_check_tx, monero_check, std::shared_ptr<monero_check_tx>> py_monero_check_tx;
  py::class_<monero_check_reserve, monero_check, std::shared_ptr<monero_check_reserve>> py_monero_check_reserve;
  py::class_<monero_multisig_info, serializable_struct, std::shared_ptr<monero_multisig_info>> py_monero_multisig_info;
  py::class_<monero_multisig_init_result, serializable_struct, std::shared_ptr<monero_multisig_init_result>> py_monero_multisig_init_result;
  py::class_<monero_multisig_sign_result, serializable_struct, std::shared_ptr<monero_multisig_sign_result>> py_monero_multisig_sign_result;
  py::class_<monero_address_book_entry, serializable_struct, std::shared_ptr<monero_address_book_entry>> py_monero_address_book_entry;
  py::class_<monero_wallet_listener, PyMoneroWalletListener, std::shared_ptr<monero_wallet_listener>> py_monero_wallet_listener;
  py::class_<monero_daemon_listener, PyMoneroDaemonListener, std::shared_ptr<monero_daemon_listener>> py_monero_daemon_listener;
  py::class_<monero_daemon, PyMoneroDaemon, std::shared_ptr<monero_daemon>> py_monero_daemon;
  py::class_<monero_daemon_rpc, monero_daemon, std::shared_ptr<monero_daemon_rpc>> py_monero_daemon_rpc;
  py::class_<monero_wallet, PyMoneroWallet, std::shared_ptr<monero_wallet>> py_monero_wallet;
  py::class_<monero_wallet_keys, monero_wallet, std::shared_ptr<monero_wallet_keys>> py_monero_wallet_keys;
  py::class_<monero_wallet_full, monero_wallet, std::shared_ptr<monero_wallet_full>> py_monero_wallet_full;
  py::class_<monero_wallet_rpc, monero_wallet, std::shared_ptr<monero_wallet_rpc>> py_monero_wallet_rpc;
  py::class_<PyMoneroUtils> py_monero_utils;
  py::class_<PyGenUtils> py_gen_utils;

  py::class_<monero_tx_height_comparator, std::shared_ptr<monero_tx_height_comparator>> py_tx_height_comparator;
  py::class_<monero_incoming_transfer_comparator, std::shared_ptr<monero_incoming_transfer_comparator>> py_incoming_transfer_comparator;
  py::class_<monero_output_comparator, std::shared_ptr<monero_output_comparator>> py_output_comparator;

  explicit PyMoneroTypes(py::module_& m) :
    py_serializable_struct(m, "SerializableStruct"),
    py_monero_rpc_payment_info(m, "MoneroRpcPaymentInfo"),
    py_monero_rpc_connection(m, "MoneroRpcConnection"),
    py_monero_zmq_publication(m, "MoneroZmqPublication"),
    py_monero_zmq_subscriber(m, "MoneroZmqSubscriber"),
    py_monero_ssl_options(m, "SslOptions"),
    py_monero_version(m, "MoneroVersion"),
    py_monero_block_header(m, "MoneroBlockHeader"),
    py_monero_block(m, "MoneroBlock"),
    py_monero_tx(m, "MoneroTx"),
    py_monero_key_image(m, "MoneroKeyImage"),
    py_monero_output(m, "MoneroOutput"),
    py_monero_wallet_config(m, "MoneroWalletConfig"),
    py_monero_subaddress(m, "MoneroSubaddress"),
    py_monero_sync_result(m, "MoneroSyncResult"),
    py_monero_account(m, "MoneroAccount"),
    py_monero_account_tag(m, "MoneroAccountTag"),
    py_monero_destination(m, "MoneroDestination"),
    py_monero_transfer(m, "MoneroTransfer"),
    py_monero_incoming_transfer(m, "MoneroIncomingTransfer"),
    py_monero_outgoing_transfer(m, "MoneroOutgoingTransfer"),
    py_monero_transfer_query(m, "MoneroTransferQuery"),
    py_monero_output_wallet(m, "MoneroOutputWallet"),
    py_monero_output_query(m, "MoneroOutputQuery"),
    py_monero_tx_wallet(m, "MoneroTxWallet"),
    py_monero_tx_query(m, "MoneroTxQuery"),
    py_monero_tx_set(m, "MoneroTxSet"),
    py_monero_integrated_address(m, "MoneroIntegratedAddress"),
    py_monero_decoded_address(m, "MoneroDecodedAddress"),
    py_monero_tx_config(m, "MoneroTxConfig"),
    py_monero_key_image_export_result(m, "MoneroKeyImageExportResult"),
    py_monero_key_image_import_result(m, "MoneroKeyImageImportResult"),
    py_monero_message_signature_result(m, "MoneroMessageSignatureResult"),
    py_monero_check(m, "MoneroCheck"),
    py_monero_check_tx(m, "MoneroCheckTx"),
    py_monero_check_reserve(m, "MoneroCheckReserve"),
    py_monero_multisig_info(m, "MoneroMultisigInfo"),
    py_monero_multisig_init_result(m, "MoneroMultisigInitResult"),
    py_monero_multisig_sign_result(m, "MoneroMultisigSignResult"),
    py_monero_address_book_entry(m, "MoneroAddressBookEntry"),
    py_monero_wallet_listener(m, "MoneroWalletListener"),
    py_monero_daemon_listener(m, "MoneroDaemonListener"),
    py_monero_daemon(m, "MoneroDaemon"),
    py_monero_daemon_rpc(m, "MoneroDaemonRpc"),
    py_monero_wallet(m, "MoneroWallet"),
    py_monero_wallet_keys(m, "MoneroWalletKeys"),
    py_monero_wallet_full(m, "MoneroWalletFull"),
    py_monero_wallet_rpc(m, "MoneroWalletRpc"),
    py_monero_utils(m, "MoneroUtils"),
    py_gen_utils(m, "GenUtils"),
    py_tx_height_comparator(m, "TxHeightComparator"),
    py_incoming_transfer_comparator(m, "IncomingTransferComparator"),
    py_output_comparator(m, "OutputComparator")
  {}
};

void py_monero_bind_vectors_and_maps(py::module_& m);
void py_monero_bind_errors_and_enums(py::module_& m);
void py_monero_bind_common(py::module_& m, PyMoneroTypes& t);
void py_monero_bind_daemon(py::module_& m, PyMoneroTypes& t);
void py_monero_bind_wallet(py::module_& m, PyMoneroTypes& t);
void py_monero_bind_utils(py::module_& m, PyMoneroTypes& t);
