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
#include "py_monero_types.h"

PyMoneroTypes::PyMoneroTypes(py::module_& m) :
  py_serializable_struct(m, "SerializableStruct"),
  py_monero_rpc_payment_info(m, "MoneroRpcPaymentInfo"),
  py_monero_rpc_connection(m, "MoneroRpcConnection"),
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

PYBIND11_MODULE(monero, m) {
  m.doc() = "";

  PyMoneroTypes t(m);

  py_monero_bind_vectors_and_maps(m);
  py_monero_bind_errors_and_enums(m);
  py_monero_bind_common(m, t);
  py_monero_bind_daemon(m, t);
  py_monero_bind_wallet(m, t);
  py_monero_bind_utils(m, t);
}
