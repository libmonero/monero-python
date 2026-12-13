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
#include "py_monero_bindings.h"
#include "py_monero_helpers.h"
#include "wallet/monero_wallet_full.h"

// declared in monero-cpp's monero_wallet_full.cpp but not exposed by any header
// TODO monero-cpp: declare get_default_ringdb_path() in monero_wallet_full.h, and remove this declaration
namespace monero {
  std::string get_default_ringdb_path(cryptonote::network_type nettype);
}

// The full wallet has its own source because monero_wallet_full.h includes wallet2.h of monero-project, which about doubles what a source of
// the bindings has to parse, and nothing else of the bindings needs it.
using PyMoneroWalletFull = registered_class<py::class_<monero_wallet_full, monero_wallet, std::shared_ptr<monero_wallet_full>>>;

void py_monero_register_wallet_full(py::module_& m) {
  PyMoneroWalletFull(m, "MoneroWalletFull");
}

void py_monero_bind_wallet_full(py::module_& m) {
  PyMoneroWalletFull py_monero_wallet_full;

  py_monero_wallet_full
    .def_static("wallet_exists", [](const std::string& path) {
      MONERO_CATCH_AND_RETHROW(monero_wallet_full::wallet_exists(path));
    }, py::arg("path"), py::call_guard<py::gil_scoped_release>())
    .def_static("open_wallet", [](const std::string& path, const std::string& password, monero_network_type nettype, bool regtest) {
      MONERO_CATCH_AND_RETHROW(make_gil_free_holder(monero_wallet_full::open_wallet(path, password, nettype, regtest)));
    }, py::arg("path"), py::arg("password"), py::arg("nettype"), py::arg("regtest") = false, py::call_guard<py::gil_scoped_release>())
    .def_static("open_wallet_data", [](const std::string& password, monero_network_type nettype, const std::string& keys_data, const std::string& cache_data, const std::shared_ptr<monero_rpc_connection>& daemon_connection, bool regtest) {
      MONERO_CATCH_AND_RETHROW(make_gil_free_holder(monero_wallet_full::open_wallet_data(password, nettype, keys_data, cache_data, daemon_connection, nullptr, regtest)));
    }, py::arg("password"), py::arg("nettype"), py::arg("keys_data"), py::arg("cache_data"), py::arg("daemon_connection") = py::none(), py::arg("regtest") = false, py::call_guard<py::gil_scoped_release>())
    .def_static("create_wallet", [](const monero_wallet_config& config) {
      MONERO_CATCH_AND_RETHROW(make_gil_free_holder(monero_wallet_full::create_wallet(config)));
    }, py::arg("config"), py::call_guard<py::gil_scoped_release>())
    .def_static("get_seed_languages", []() {
      MONERO_CATCH_AND_RETHROW(monero_wallet_full::get_seed_languages());
    }, py::call_guard<py::gil_scoped_release>())
    .def_static("get_default_ringdb_path", [](monero_network_type nettype) {
      MONERO_CATCH_AND_RETHROW(get_default_ringdb_path(static_cast<cryptonote::network_type>(nettype)));
    }, py::arg("nettype"))
    // stops the syncing and aborts the requests to the daemon, as close() does first: without the GIL, as the sync thread takes it to notify the python listeners
    .def("request_shutdown", [](monero_wallet_full& self) {
      MONERO_CATCH_AND_RETHROW(self.request_shutdown());
    }, py::call_guard<py::gil_scoped_release>())
    // the buffers wait for the sync, whose thread takes the GIL to notify the python listeners
    .def("get_keys_file_buffer", [](monero_wallet_full& self, const std::string& password, bool view_only) -> py::bytes {
      MONERO_CATCH_AND_RETHROW(py::bytes(call_without_gil([&] { return self.get_keys_file_buffer(password, view_only); })));
    }, py::arg("password"), py::arg("view_only"))
    .def("get_cache_file_buffer", [](monero_wallet_full& self) -> py::bytes {
      MONERO_CATCH_AND_RETHROW(py::bytes(call_without_gil([&] { return self.get_cache_file_buffer(); })));
    });
}
