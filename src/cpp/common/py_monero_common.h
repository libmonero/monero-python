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

#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <boost/optional.hpp>
#include <cstdint>
#include <vector>

#include "py_monero_shutdown.h"
#include "common/monero_error.h"
#include "common/monero_rpc_connection.h"
#include "daemon/monero_daemon_model.h"
// the classes of the vectors that are opaque below: they cost nothing, monero_rpc_connection.h has most of what it includes
#include "wallet/monero_wallet_model.h"

using namespace monero;
namespace py = pybind11;

// ------------------------------ Utilities ---------------------------------

namespace pybind11 { namespace detail {

  template <typename T>
  struct type_caster<boost::optional<T>> {
  private:
    using ValueCaster = make_caster<T>;

  public:
    PYBIND11_TYPE_CASTER(boost::optional<T>, _("Optional[") + ValueCaster::name + _("]"));

    bool load(handle src, bool convert) {
      if (src.is_none()) {
        value = boost::none;
        return true;
      }
      ValueCaster caster;
      if (!caster.load(src, convert)) {
        return false;
      }
      value = cast_op<T&&>(std::move(caster));
      return true;
    }

    static handle cast(const boost::optional<T>& src, return_value_policy policy, handle parent) {
      if (!src) {
        return none().inc_ref();
      }
      return ValueCaster::cast(*src, policy, parent);
    }
  };

  // A list of the objects of the model that is not one of the opaque vectors below, and that python gives as a list: as an argument, or as
  // a property that is set. None in it would be a null shared_ptr, which monero-cpp dereferences (serialize, ==, repr...): it is a TypeError,
  // as it is for an argument that is not optional. The opaque vectors do the same with their own overloads (reject_none)
  template <typename T, typename Alloc>
  struct type_caster<std::vector<std::shared_ptr<T>, Alloc>> : list_caster<std::vector<std::shared_ptr<T>, Alloc>, std::shared_ptr<T>> {
    using Base = list_caster<std::vector<std::shared_ptr<T>, Alloc>, std::shared_ptr<T>>;

    bool load(handle src, bool convert) {
      if (!Base::load(src, convert)) return false;
      for (const auto& item : this->value) {
        if (!item) throw type_error("the elements of a list of objects must not be None");
      }
      return true;
    }
  };

}}

// Opaque containers, which the bindings of the module bind as VectorInt, VectorMoneroTx, ... They are declared here, all of them and nowhere
// else, because every source has to see the same ones, and before any code that casts them, the overrides of python in the headers of the daemon
// and of the wallet included: a source that does not see one casts that vector as a list, and the same type would have two casters in the module
PYBIND11_MAKE_OPAQUE(std::vector<int>);
PYBIND11_MAKE_OPAQUE(std::vector<uint8_t>);
PYBIND11_MAKE_OPAQUE(std::vector<uint32_t>);
PYBIND11_MAKE_OPAQUE(std::vector<uint64_t>);
PYBIND11_MAKE_OPAQUE(std::vector<std::string>);
PYBIND11_MAKE_OPAQUE(std::vector<std::shared_ptr<monero_block>>);
PYBIND11_MAKE_OPAQUE(std::vector<std::shared_ptr<monero_block_header>>);
PYBIND11_MAKE_OPAQUE(std::vector<std::shared_ptr<monero_tx>>);
PYBIND11_MAKE_OPAQUE(std::vector<std::shared_ptr<monero_output>>);
PYBIND11_MAKE_OPAQUE(std::vector<std::shared_ptr<monero_tx_wallet>>);
PYBIND11_MAKE_OPAQUE(std::vector<std::shared_ptr<monero_output_wallet>>);
PYBIND11_MAKE_OPAQUE(std::vector<std::shared_ptr<monero_transfer>>);
PYBIND11_MAKE_OPAQUE(std::vector<std::shared_ptr<monero_incoming_transfer>>);
PYBIND11_MAKE_OPAQUE(std::vector<std::shared_ptr<monero_outgoing_transfer>>);
PYBIND11_MAKE_OPAQUE(std::vector<monero_subaddress>);
PYBIND11_MAKE_OPAQUE(std::vector<std::shared_ptr<monero_destination>>);
PYBIND11_MAKE_OPAQUE(std::vector<std::shared_ptr<monero_account_tag>>);

// Calls a method of a listener that python overrides, which a thread of C++ (the poller of a daemon or of a wallet) calls. The exception of the
// override cannot go back to python through that thread: monero-cpp would only log it, at a level that is off by default, and the listener
// would stop without a sign. It goes to sys.unraisablehook instead, which prints it, as python does for the exception of a callback
// that nobody is waiting for. Once the interpreter is exiting the listener is not called, see py_monero_shutdown.h
// TODO monero-cpp: that guard is a workaround for the poller that swallows the end of its thread, see py_monero_shutdown.h
#define PY_LISTENER_OVERRIDE(base, name, ...)                    \
  py_shutdown::listener_call listener_call_guard;                \
  if (!listener_call_guard) return;                              \
  try {                                                          \
    PYBIND11_OVERRIDE(void, base, name, __VA_ARGS__);            \
  } catch (py::error_already_set& e) {                           \
    py::gil_scoped_acquire gil;                                  \
    e.discard_as_unraisable(#name);                              \
  }

/**
 * Collection of python generic utilities.
 */
class PyGenUtils {
public:
  static std::string serialize(const py::dict& d);
  static py::dict deserialize(const std::string& s);

  /**
   * Parse the raw body of a RPC response with python's json, which keeps the empty objects and arrays, the empty strings, null and
   * the exact value of the integers, that a property tree loses. An error response raises as monero-cpp raises it.
   *
   * @param body is the raw body of the response
   * @param method is the method of the request
   * @param uri is the url path of the request
   * @param json_rpc indicates if the request is a JSON-RPC one, which returns the result of the response
   * @return the result of a JSON-RPC response, or the whole response of a path request
   */
  static py::object parse_rpc_response(const std::string& body, const std::string& method, const std::string& uri, bool json_rpc);

  /**
   * Serialize a struct with the non-empty strings of the given keys replaced by ***, at any depth.
   *
   * @param s is the struct to serialize
   * @param keys are the json keys of the secrets to hide, like "password"
   * @param url_keys are the json keys of the uris, whose credentials (user:password@) are hidden too, like "uri"
   * @return the json of the struct without its secrets
   */
  static std::string serialize_redacted(const serializable_struct& s, const std::vector<std::string>& keys, const std::vector<std::string>& url_keys = {});

  /**
   * Represent a struct as the name of its python type with its json.
   *
   * @param self is the struct
   * @param json is the json to show
   * @return the representation, like MoneroTx({...})
   */
  static py::str repr(const py::object& self, const std::string& json);
};

/**
 * Parameters of a RPC request, given from python. They are serialized to json when the request is built, with the GIL held, so that
 * sending the request needs no python and runs without it.
 */
struct PyMoneroRequestParams : public monero_request_params {
public:
  boost::optional<std::string> m_json;

  PyMoneroRequestParams() { }
  PyMoneroRequestParams(const boost::optional<py::object>& py_params);

  rapidjson::Value to_rapidjson_val(rapidjson::Document::AllocatorType& allocator) const override;
};
