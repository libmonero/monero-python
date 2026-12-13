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

#include <pybind11/stl_bind.h>
#include <pybind11/eval.h>
#include "common/py_monero_common.h"
#include "wallet/monero_wallet.h"

struct PyMoneroTransfer : public monero_transfer {
public:
  using monero_transfer::monero_transfer;

  boost::optional<bool> is_incoming() const override {
    PYBIND11_OVERRIDE_PURE(boost::optional<bool>, monero_transfer, is_incoming);
  }
};

class PyMoneroWalletListener : public monero_wallet_listener {
public:

  void on_sync_progress(uint64_t height, uint64_t start_height, uint64_t end_height, double percent_done, const std::string& message) override {
    PY_LISTENER_OVERRIDE(monero_wallet_listener, on_sync_progress, height, start_height, end_height, percent_done, message);
  }

  void on_new_block(uint64_t height) override {
    PY_LISTENER_OVERRIDE(monero_wallet_listener, on_new_block, height);
  }

  void on_balances_changed(uint64_t new_balance, uint64_t new_unlocked_balance) override {
    PY_LISTENER_OVERRIDE(monero_wallet_listener, on_balances_changed, new_balance, new_unlocked_balance);
  }

  void on_output_received(const monero_output_wallet& output) override {
    // TODO monero-cpp: that guard is a workaround for the poller that swallows the end of its thread, see py_monero_shutdown.h
    py_shutdown::listener_call listener_call_guard;
    if (!listener_call_guard) return;
    try {
      py::gil_scoped_acquire gil;
      py::function override = py::get_override(static_cast<const monero_wallet_listener*>(this), "on_output_received");
      if (override) override(copy_notified_output(output));
      else monero_wallet_listener::on_output_received(output);
    } catch (py::error_already_set& e) {
      py::gil_scoped_acquire gil;
      e.discard_as_unraisable("on_output_received");
    }
  }

  void on_output_spent(const monero_output_wallet& output) override {
    // TODO monero-cpp: that guard is a workaround for the poller that swallows the end of its thread, see py_monero_shutdown.h
    py_shutdown::listener_call listener_call_guard;
    if (!listener_call_guard) return;
    try {
      py::gil_scoped_acquire gil;
      py::function override = py::get_override(static_cast<const monero_wallet_listener*>(this), "on_output_spent");
      if (override) override(copy_notified_output(output));
      else monero_wallet_listener::on_output_spent(output);
    } catch (py::error_already_set& e) {
      py::gil_scoped_acquire gil;
      e.discard_as_unraisable("on_output_spent");
    }
  }

private:

  /**
   * The wallets notify a reference to an output of a tx that they free after the notification, and pybind11 would give python an
   * isolated copy of the output, which is not one of the inputs or outputs of its tx. The listener gets the output of a copy of the tx
   * instead: `output in output.tx.inputs` (or `outputs`) holds, and the tx stays as it was notified after the wallet frees it.
   *
   * @param output notified output
   * @return the output of a copy of its tx, or a copy of the output if it is not one of the inputs or outputs of its tx
   */
  static std::shared_ptr<monero_output_wallet> copy_notified_output(const monero_output_wallet& output) {
    std::shared_ptr<monero_tx_wallet> tx = std::dynamic_pointer_cast<monero_tx_wallet>(output.m_tx);
    if (tx == nullptr) return std::make_shared<monero_output_wallet>(output);

    // find the output in its tx
    bool is_input = true;
    auto index = find_output(tx->m_inputs, output);
    if (index == boost::none) {
      is_input = false;
      index = find_output(tx->m_outputs, output);
    }
    if (index == boost::none) return std::make_shared<monero_output_wallet>(output);

    // copy the tx, which does not copy its block: the copy gets one with the same header
    std::shared_ptr<monero_tx_wallet> tx_copy = tx->copy(tx, std::make_shared<monero_tx_wallet>());
    if (tx->m_block != nullptr) {
      std::shared_ptr<monero_block> block_copy = std::make_shared<monero_block>();
      tx->m_block->monero_block_header::copy(tx->m_block, block_copy);
      block_copy->m_txs.push_back(tx_copy);
      tx_copy->m_block = block_copy;
    }

    // like monero-java, which rebuilds the notified tx in its jni layer, the tx is confirmed if it has a height and in the pool otherwise.
    // Only the fields that the wallet did not set: the rpc wallet notifies the txs that it gets from get_txs(), which have them
    // TODO monero-cpp: the full wallet notifies txs without m_is_confirmed and m_in_tx_pool (monero_wallet_full.cpp notify_outputs()),
    // set them there and remove this
    if (tx_copy->m_is_confirmed == boost::none) {
      bool is_confirmed = tx_copy->get_height() != boost::none;
      tx_copy->m_is_confirmed = is_confirmed;
      if (tx_copy->m_in_tx_pool == boost::none) tx_copy->m_in_tx_pool = !is_confirmed;
      if (is_confirmed && tx_copy->m_is_failed == boost::none) tx_copy->m_is_failed = false;
    }

    const std::vector<std::shared_ptr<monero_output>>& outputs_copy = is_input ? tx_copy->m_inputs : tx_copy->m_outputs;
    return std::static_pointer_cast<monero_output_wallet>(outputs_copy[index.get()]);
  }

  static boost::optional<size_t> find_output(const std::vector<std::shared_ptr<monero_output>>& outputs, const monero_output_wallet& output) {
    for (size_t i = 0; i < outputs.size(); i++) {
      if (outputs[i].get() == &output) return i;
    }
    return boost::none;
  }
};

// the opaque vectors of the wallet are declared with the other ones, in py_monero_common.h

class PyMoneroWallet : public monero_wallet {
public:
  PyMoneroWallet() { }
  virtual ~PyMoneroWallet() = default;

  bool is_view_only() const override {
    PYBIND11_OVERRIDE(bool, monero_wallet, is_view_only);
  }

  void set_daemon_connection(const std::string& uri, const std::string& username = "", const std::string& password = "", const std::string& proxy = "", const boost::optional<bool>& is_trusted = boost::none) override {
    PYBIND11_OVERRIDE(void, monero_wallet, set_daemon_connection, uri, username, password, proxy, is_trusted);
  }

  void set_daemon_connection(const std::shared_ptr<monero_rpc_connection>& connection, const boost::optional<bool>& is_trusted = boost::none) override {
    PYBIND11_OVERRIDE(void, monero_wallet, set_daemon_connection, connection, is_trusted);
  }

  std::shared_ptr<monero_rpc_connection> get_daemon_connection() const override {
    PYBIND11_OVERRIDE(std::shared_ptr<monero_rpc_connection>, monero_wallet, get_daemon_connection);
  }

  bool is_connected_to_daemon() const override {
    PYBIND11_OVERRIDE(bool, monero_wallet, is_connected_to_daemon);
  }

  bool is_daemon_synced() const override {
    PYBIND11_OVERRIDE(bool, monero_wallet, is_daemon_synced);
  }

  bool is_daemon_trusted() const override {
    PYBIND11_OVERRIDE(bool, monero_wallet, is_daemon_trusted);
  }

  bool is_synced() const override {
    PYBIND11_OVERRIDE(bool, monero_wallet, is_synced);
  }

  monero_version get_version() const override {
    PYBIND11_OVERRIDE(monero_version, monero_wallet, get_version);
  }

  std::string get_path() const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_path);
  }

  monero_network_type get_network_type() const override {
    PYBIND11_OVERRIDE(monero_network_type, monero_wallet, get_network_type);
  }

  std::string get_seed() const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_seed);
  }

  std::string get_seed_language() const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_seed_language);
  }

  std::string get_public_view_key() const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_public_view_key);
  }

  std::string get_private_view_key() const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_private_view_key);
  }

  std::string get_public_spend_key() const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_public_spend_key);
  }

  std::string get_private_spend_key() const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_private_spend_key);
  }

  std::string get_primary_address() const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_primary_address);
  }

  std::string get_address(const uint32_t account_idx, const uint32_t subaddress_idx) const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_address, account_idx, subaddress_idx);
  }

  monero_subaddress get_address_index(const std::string& address) const override {
    PYBIND11_OVERRIDE(monero_subaddress, monero_wallet, get_address_index, address);
  }

  monero_integrated_address get_integrated_address(const std::string& standard_address = "", const std::string& payment_id = "") const override {
    PYBIND11_OVERRIDE(monero_integrated_address, monero_wallet, get_integrated_address, standard_address, payment_id);
  }

  monero_integrated_address decode_integrated_address(const std::string& integrated_address) const override {
    PYBIND11_OVERRIDE(monero_integrated_address, monero_wallet, decode_integrated_address, integrated_address);
  }

  uint64_t get_height() const override {
    PYBIND11_OVERRIDE(uint64_t, monero_wallet, get_height);
  }

  uint64_t get_restore_height() const override {
    PYBIND11_OVERRIDE(uint64_t, monero_wallet, get_restore_height);
  }

  void set_restore_height(uint64_t restore_height) override {
    PYBIND11_OVERRIDE(void, monero_wallet, set_restore_height, restore_height);
  }

  uint64_t get_daemon_height() const override {
    PYBIND11_OVERRIDE(uint64_t, monero_wallet, get_daemon_height);
  }

  uint64_t get_daemon_max_peer_height() const override {
    PYBIND11_OVERRIDE(uint64_t, monero_wallet, get_daemon_max_peer_height);
  }

  uint64_t get_height_by_date(uint16_t year, uint8_t month, uint8_t day) const override {
    PYBIND11_OVERRIDE(uint64_t, monero_wallet, get_height_by_date, year, month, day);
  }

  void add_listener(monero_wallet_listener& listener) override {
    PYBIND11_OVERRIDE(void, monero_wallet, add_listener, listener);
  }

  void remove_listener(monero_wallet_listener& listener) override {
    PYBIND11_OVERRIDE(void, monero_wallet, remove_listener, listener);
  }

  std::set<monero_wallet_listener*> get_listeners() override {
    PYBIND11_OVERRIDE(std::set<monero_wallet_listener*>, monero_wallet, get_listeners);
  }

  monero_sync_result sync() override {
    PYBIND11_OVERRIDE(monero_sync_result, monero_wallet, sync);
  }

  monero_sync_result sync(monero_wallet_listener& listener) override {
    PYBIND11_OVERRIDE(monero_sync_result, monero_wallet, sync, listener);
  }

  monero_sync_result sync(uint64_t start_height) override {
    PYBIND11_OVERRIDE(monero_sync_result, monero_wallet, sync, start_height);
  }

  monero_sync_result sync(uint64_t start_height, monero_wallet_listener& listener) override {
    PYBIND11_OVERRIDE(monero_sync_result, monero_wallet, sync, start_height, listener);
  }

  void start_syncing(uint64_t sync_period_in_ms = 10000) override {
    PYBIND11_OVERRIDE(void, monero_wallet, start_syncing, sync_period_in_ms);
  }

  void stop_syncing() override {
    PYBIND11_OVERRIDE(void, monero_wallet, stop_syncing);
  }

  void scan_txs(const std::vector<std::string>& tx_hashes) override {
    PYBIND11_OVERRIDE(void, monero_wallet, scan_txs, tx_hashes);
  }

  void rescan_spent() override {
    PYBIND11_OVERRIDE(void, monero_wallet, rescan_spent);
  }

  void rescan_blockchain() override {
    PYBIND11_OVERRIDE(void, monero_wallet, rescan_blockchain);
  }

  uint64_t get_balance() const override {
    PYBIND11_OVERRIDE(uint64_t, monero_wallet, get_balance);
  }

  uint64_t get_balance(uint32_t account_idx) const override {
    PYBIND11_OVERRIDE(uint64_t, monero_wallet, get_balance, account_idx);
  }

  uint64_t get_balance(uint32_t account_idx, uint32_t subaddress_idx) const override {
    PYBIND11_OVERRIDE(uint64_t, monero_wallet, get_balance, account_idx, subaddress_idx);
  }

  uint64_t get_unlocked_balance() const override {
    PYBIND11_OVERRIDE(uint64_t, monero_wallet, get_unlocked_balance);
  }

  uint64_t get_unlocked_balance(uint32_t account_idx) const override {
    PYBIND11_OVERRIDE(uint64_t, monero_wallet, get_unlocked_balance, account_idx);
  }

  uint64_t get_unlocked_balance(uint32_t account_idx, uint32_t subaddress_idx) const override {
    PYBIND11_OVERRIDE(uint64_t, monero_wallet, get_unlocked_balance, account_idx, subaddress_idx);
  }

  std::vector<monero_account> get_accounts() const override {
    PYBIND11_OVERRIDE(std::vector<monero_account>, monero_wallet, get_accounts);
  }

  std::vector<monero_account> get_accounts(bool include_subaddresses) const override {
    PYBIND11_OVERRIDE(std::vector<monero_account>, monero_wallet, get_accounts, include_subaddresses);
  }

  std::vector<monero_account> get_accounts(const std::string& tag) const override {
    PYBIND11_OVERRIDE(std::vector<monero_account>, monero_wallet, get_accounts, tag);
  }

  std::vector<monero_account> get_accounts(bool include_subaddresses, const std::string& tag) const override {
    PYBIND11_OVERRIDE(std::vector<monero_account>, monero_wallet, get_accounts, include_subaddresses, tag);
  }

  monero_account get_account(uint32_t account_idx) const override {
    PYBIND11_OVERRIDE(monero_account, monero_wallet, get_account, account_idx);
  }

  monero_account get_account(const uint32_t account_idx, bool include_subaddresses) const override {
    PYBIND11_OVERRIDE(monero_account, monero_wallet, get_account, account_idx, include_subaddresses);
  }

  monero_account create_account(const std::string& label = "") override {
    PYBIND11_OVERRIDE(monero_account, monero_wallet, create_account, label);
  }

  void tag_accounts(const std::string& tag, const std::vector<uint32_t>& account_indices) override {
    PYBIND11_OVERRIDE(void, monero_wallet, tag_accounts, tag, account_indices);
  }

  void untag_accounts(const std::vector<uint32_t>& account_indices) override {
    PYBIND11_OVERRIDE(void, monero_wallet, untag_accounts, account_indices);
  }

  std::vector<std::shared_ptr<monero_account_tag>> get_account_tags() const override {
    PYBIND11_OVERRIDE(std::vector<std::shared_ptr<monero_account_tag>>, monero_wallet, get_account_tags);
  }

  void set_account_tag_label(const std::string& tag, const std::string& label) override {
    PYBIND11_OVERRIDE(void, monero_wallet, set_account_tag_label, tag, label);
  }

  std::vector<monero_subaddress> get_subaddresses(uint32_t account_idx) const override {
    PYBIND11_OVERRIDE(std::vector<monero_subaddress>, monero_wallet, get_subaddresses, account_idx);
  }

  std::vector<monero_subaddress> get_subaddresses(uint32_t account_idx, const std::vector<uint32_t>& subaddress_indices) const override {
    PYBIND11_OVERRIDE(std::vector<monero_subaddress>, monero_wallet, get_subaddresses, account_idx, subaddress_indices);
  }

  monero_subaddress get_subaddress(uint32_t account_idx, uint32_t subaddress_idx) const override {
    PYBIND11_OVERRIDE(monero_subaddress, monero_wallet, get_subaddress, account_idx, subaddress_idx);
  }

  monero_subaddress create_subaddress(uint32_t account_idx, const std::string& label = "") override {
    PYBIND11_OVERRIDE(monero_subaddress, monero_wallet, create_subaddress, account_idx, label);
  }

  void set_subaddress_label(uint32_t account_idx, uint32_t subaddress_idx, const std::string& label = "") override {
    PYBIND11_OVERRIDE(void, monero_wallet, set_subaddress_label, account_idx, subaddress_idx, label);
  }

  std::vector<std::shared_ptr<monero_tx_wallet>> get_txs() const override {
    PYBIND11_OVERRIDE(std::vector<std::shared_ptr<monero_tx_wallet>>, monero_wallet, get_txs);
  }

  std::vector<std::shared_ptr<monero_tx_wallet>> get_txs(const monero_tx_query& query) const override {
    PYBIND11_OVERRIDE(std::vector<std::shared_ptr<monero_tx_wallet>>, monero_wallet, get_txs, query);
  }

  std::vector<std::shared_ptr<monero_transfer>> get_transfers(const monero_transfer_query& query) const override {
    PYBIND11_OVERRIDE(std::vector<std::shared_ptr<monero_transfer>>, monero_wallet, get_transfers, query);
  }

  std::vector<std::shared_ptr<monero_output_wallet>> get_outputs(const monero_output_query& query) const override {
    PYBIND11_OVERRIDE(std::vector<std::shared_ptr<monero_output_wallet>>, monero_wallet, get_outputs, query);
  }

  std::string export_outputs(bool all = false) const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, export_outputs, all);
  }

  int import_outputs(const std::string& outputs_hex) override {
    PYBIND11_OVERRIDE(int, monero_wallet, import_outputs, outputs_hex);
  }

  std::shared_ptr<monero_key_image_export_result> export_key_images(bool all = false) const override {
    PYBIND11_OVERRIDE(std::shared_ptr<monero_key_image_export_result>, monero_wallet, export_key_images, all);
  }

  std::shared_ptr<monero_key_image_import_result> import_key_images(const std::vector<std::shared_ptr<monero_key_image>>& key_images, uint64_t offset = 0) override {
    PYBIND11_OVERRIDE(std::shared_ptr<monero_key_image_import_result>, monero_wallet, import_key_images, key_images, offset);
  }

  void freeze_output(const std::string& key_image) override {
    PYBIND11_OVERRIDE(void, monero_wallet, freeze_output, key_image);
  }

  void thaw_output(const std::string& key_image) override {
    PYBIND11_OVERRIDE(void, monero_wallet, thaw_output, key_image);
  }

  bool is_output_frozen(const std::string& key_image) override {
    PYBIND11_OVERRIDE(bool, monero_wallet, is_output_frozen, key_image);
  }

  monero_tx_priority get_default_fee_priority() const override {
    PYBIND11_OVERRIDE(monero_tx_priority, monero_wallet, get_default_fee_priority);
  }

  std::shared_ptr<monero_tx_wallet> create_tx(const monero_tx_config& config) override {
    PYBIND11_OVERRIDE(std::shared_ptr<monero_tx_wallet>, monero_wallet, create_tx, config);
  }

  std::vector<std::shared_ptr<monero_tx_wallet>> create_txs(const monero_tx_config& config) override {
    PYBIND11_OVERRIDE(std::vector<std::shared_ptr<monero_tx_wallet>>, monero_wallet, create_txs, config);
  }

  std::vector<std::shared_ptr<monero_tx_wallet>> sweep_unlocked(const monero_tx_config& config) override {
    PYBIND11_OVERRIDE(std::vector<std::shared_ptr<monero_tx_wallet>>, monero_wallet, sweep_unlocked, config);
  }

  std::shared_ptr<monero_tx_wallet> sweep_output(const monero_tx_config& config) override {
    PYBIND11_OVERRIDE(std::shared_ptr<monero_tx_wallet>, monero_wallet, sweep_output, config);
  }

  std::vector<std::shared_ptr<monero_tx_wallet>> sweep_dust(bool relay) override {
    PYBIND11_OVERRIDE(std::vector<std::shared_ptr<monero_tx_wallet>>, monero_wallet, sweep_dust, relay);
  }

  std::string relay_tx(const std::string& tx_metadata) override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, relay_tx, tx_metadata);
  }

  std::string relay_tx(const monero_tx_wallet& tx) override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, relay_tx, tx);
  }

  std::vector<std::string> relay_txs(const std::vector<std::shared_ptr<monero_tx_wallet>>& txs) override {
    PYBIND11_OVERRIDE(std::vector<std::string>, monero_wallet, relay_txs, txs);
  }

  std::vector<std::string> relay_txs(const std::vector<std::string>& tx_metadatas) override {
    PYBIND11_OVERRIDE(std::vector<std::string>, monero_wallet, relay_txs, tx_metadatas);
  }

  monero_tx_set describe_tx_set(const monero_tx_set& tx_set) override {
    PYBIND11_OVERRIDE(monero_tx_set, monero_wallet, describe_tx_set, tx_set);
  }

  monero_tx_set sign_txs(const std::string& unsigned_tx_hex) override {
    PYBIND11_OVERRIDE(monero_tx_set, monero_wallet, sign_txs, unsigned_tx_hex);
  }

  std::vector<std::string> submit_txs(const std::string& signed_tx_hex) override {
    PYBIND11_OVERRIDE(std::vector<std::string>, monero_wallet, submit_txs, signed_tx_hex);
  }

  std::string sign_message(const std::string& msg, monero_message_signature_type signature_type, uint32_t account_idx = 0, uint32_t subaddress_idx = 0) const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, sign_message, msg, signature_type, account_idx, subaddress_idx);
  }

  monero_message_signature_result verify_message(const std::string& msg, const std::string& address, const std::string& signature) const override {
    PYBIND11_OVERRIDE(monero_message_signature_result, monero_wallet, verify_message, msg, address, signature);
  }

  std::string get_tx_key(const std::string& tx_hash) const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_tx_key, tx_hash);
  }

  std::shared_ptr<monero_check_tx> check_tx_key(const std::string& tx_hash, const std::string& tx_key, const std::string& address) const override {
    PYBIND11_OVERRIDE(std::shared_ptr<monero_check_tx>, monero_wallet, check_tx_key, tx_hash, tx_key, address);
  }

  std::string get_tx_proof(const std::string& tx_hash, const std::string& address, const std::string& message) const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_tx_proof, tx_hash, address, message);
  }

  std::shared_ptr<monero_check_tx> check_tx_proof(const std::string& tx_hash, const std::string& address, const std::string& message, const std::string& signature) const override {
    PYBIND11_OVERRIDE(std::shared_ptr<monero_check_tx>, monero_wallet, check_tx_proof, tx_hash, address, message, signature);
  }

  std::string get_spend_proof(const std::string& tx_hash, const std::string& message) const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_spend_proof, tx_hash, message);
  }

  bool check_spend_proof(const std::string& tx_hash, const std::string& message, const std::string& signature) const override {
    PYBIND11_OVERRIDE(bool, monero_wallet, check_spend_proof, tx_hash, message, signature);
  }

  std::string get_reserve_proof_wallet(const std::string& message) const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_reserve_proof_wallet, message);
  }

  std::string get_reserve_proof_account(uint32_t account_idx, uint64_t amount, const std::string& message) const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_reserve_proof_account, account_idx, amount, message);
  }

  std::shared_ptr<monero_check_reserve> check_reserve_proof(const std::string& address, const std::string& message, const std::string& signature) const override {
    PYBIND11_OVERRIDE(std::shared_ptr<monero_check_reserve>, monero_wallet, check_reserve_proof, address, message, signature);
  }

  std::string get_tx_note(const std::string& tx_hash) const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_tx_note, tx_hash);
  }

  std::vector<std::string> get_tx_notes(const std::vector<std::string>& tx_hashes) const override {
    PYBIND11_OVERRIDE(std::vector<std::string>, monero_wallet, get_tx_notes, tx_hashes);
  }

  void set_tx_note(const std::string& tx_hash, const std::string& note) override {
    PYBIND11_OVERRIDE(void, monero_wallet, set_tx_note, tx_hash, note);
  }

  void set_tx_notes(const std::vector<std::string>& tx_hashes, const std::vector<std::string>& notes) override {
    PYBIND11_OVERRIDE(void, monero_wallet, set_tx_notes, tx_hashes, notes);
  }

  std::vector<monero_address_book_entry> get_address_book_entries(const std::vector<uint64_t>& indices) const override {
    PYBIND11_OVERRIDE(std::vector<monero_address_book_entry>, monero_wallet, get_address_book_entries, indices);
  }

  uint64_t add_address_book_entry(const std::string& address, const std::string& description) override {
    PYBIND11_OVERRIDE(uint64_t, monero_wallet, add_address_book_entry, address, description);
  }

  void edit_address_book_entry(uint64_t index, bool set_address, const std::string& address, bool set_description, const std::string& description) override {
    PYBIND11_OVERRIDE(void, monero_wallet, edit_address_book_entry, index, set_address, address, set_description, description);
  }

  void delete_address_book_entry(uint64_t index) override {
    PYBIND11_OVERRIDE(void, monero_wallet, delete_address_book_entry, index);
  }

  std::string get_payment_uri(const monero_tx_config& config) const override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, get_payment_uri, config);
  }

  std::shared_ptr<monero_tx_config> parse_payment_uri(const std::string& uri) const override {
    PYBIND11_OVERRIDE(std::shared_ptr<monero_tx_config>, monero_wallet, parse_payment_uri, uri);
  }

  // python has no output parameters: an override of get_attribute(key) returns the value, or None for a missing key
  bool get_attribute(const std::string& key, std::string& value) const override {
    py::gil_scoped_acquire gil;
    py::function override = py::get_override(static_cast<const monero_wallet*>(this), "get_attribute");
    if (!override) return monero_wallet::get_attribute(key, value);
    boost::optional<std::string> result = override(key).cast<boost::optional<std::string>>();
    if (result == boost::none) return false;
    value = result.get();
    return true;
  }

  void set_attribute(const std::string& key, const std::string& val) override {
    PYBIND11_OVERRIDE(void, monero_wallet, set_attribute, key, val);
  }

  void start_mining(boost::optional<uint64_t> num_threads, boost::optional<bool> background_mining, boost::optional<bool> ignore_battery) override {
    PYBIND11_OVERRIDE(void, monero_wallet, start_mining, num_threads, background_mining, ignore_battery);
  }

  void stop_mining() override {
    PYBIND11_OVERRIDE(void, monero_wallet, stop_mining);
  }

  uint64_t wait_for_next_block() override {
    PYBIND11_OVERRIDE(uint64_t, monero_wallet, wait_for_next_block);
  }

  bool is_multisig_import_needed() const override {
    PYBIND11_OVERRIDE(bool, monero_wallet, is_multisig_import_needed);
  }

  bool is_multisig() const override {
    PYBIND11_OVERRIDE(bool, monero_wallet, is_multisig);
  }

  monero_multisig_info get_multisig_info() const override {
    PYBIND11_OVERRIDE(monero_multisig_info, monero_wallet, get_multisig_info);
  }

  std::string prepare_multisig() override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, prepare_multisig);
  }

  std::string make_multisig(const std::vector<std::string>& multisig_hexes, int threshold, const std::string& password) override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, make_multisig, multisig_hexes, threshold, password);
  }

  monero_multisig_init_result exchange_multisig_keys(const std::vector<std::string>& multisig_hexes, const std::string& password) override {
    PYBIND11_OVERRIDE(monero_multisig_init_result, monero_wallet, exchange_multisig_keys, multisig_hexes, password);
  }

  std::string export_multisig_hex() override {
    PYBIND11_OVERRIDE(std::string, monero_wallet, export_multisig_hex);
  }

  int import_multisig_hex(const std::vector<std::string>& multisig_hexes, bool refresh_after_import = true) override {
    PYBIND11_OVERRIDE(int, monero_wallet, import_multisig_hex, multisig_hexes, refresh_after_import);
  }

  monero_multisig_sign_result sign_multisig_tx_hex(const std::string& multisig_tx_hex) override {
    PYBIND11_OVERRIDE(monero_multisig_sign_result, monero_wallet, sign_multisig_tx_hex, multisig_tx_hex);
  }

  std::vector<std::string> submit_multisig_tx_hex(const std::string& signed_multisig_tx_hex) override {
    PYBIND11_OVERRIDE(std::vector<std::string>, monero_wallet, submit_multisig_tx_hex, signed_multisig_tx_hex);
  }

  void change_password(const std::string& old_password, const std::string& new_password) override {
    PYBIND11_OVERRIDE(void, monero_wallet, change_password, old_password, new_password);
  }

  void move_to(const std::string& path, const std::string& password) override {
    PYBIND11_OVERRIDE(void, monero_wallet, move_to, path, password);
  }

  void save() override {
    PYBIND11_OVERRIDE(void, monero_wallet, save);
  }

  void close(bool save = false) override {
    PYBIND11_OVERRIDE(void, monero_wallet, close, save);
  }

  bool is_closed() const override {
    PYBIND11_OVERRIDE(bool, monero_wallet, is_closed);
  }

};
