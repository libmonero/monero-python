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
#include "py_monero_keywords.h"
#include "wallet/monero_wallet_model.h"
#include <pybind11/eval.h>
#include <pybind11/stl_bind.h>

using VectorInt = std::vector<int>;
using VectorUint8 = std::vector<uint8_t>;
using VectorUint32 = std::vector<uint32_t>;
using VectorUint64 = std::vector<uint64_t>;
using VectorString = std::vector<std::string>;

using VectorMoneroOutgoingTransfer = std::vector<std::shared_ptr<monero_outgoing_transfer>>;
using VectorMoneroIncomingTransfer = std::vector<std::shared_ptr<monero_incoming_transfer>>;
using VectorMoneroTx = std::vector<std::shared_ptr<monero_tx>>;
using VectorMoneroTxWallet = std::vector<std::shared_ptr<monero_tx_wallet>>;
using VectorMoneroSubaddress = std::vector<monero_subaddress>;
using VectorMoneroDestination = std::vector<std::shared_ptr<monero_destination>>;

namespace {
  // the classes of the base of the model and of the rpc, see registered_class
  struct PyMoneroCommonTypes {
    registered_class<py::class_<serializable_struct, std::shared_ptr<serializable_struct>>> py_serializable_struct;
    registered_class<py::class_<monero_rpc_payment_info, serializable_struct, std::shared_ptr<monero_rpc_payment_info>>> py_monero_rpc_payment_info;
    registered_class<py::class_<monero_rpc_connection, serializable_struct, std::shared_ptr<monero_rpc_connection>>> py_monero_rpc_connection;
    registered_class<py::class_<ssl_options, serializable_struct, std::shared_ptr<ssl_options>>> py_monero_ssl_options;

    // the registered classes
    PyMoneroCommonTypes() = default;

    // registers them
    explicit PyMoneroCommonTypes(py::module_& m) :
      py_serializable_struct(m, "SerializableStruct"),
      py_monero_rpc_payment_info(m, "MoneroRpcPaymentInfo"),
      py_monero_rpc_connection(m, "MoneroRpcConnection"),
      py_monero_ssl_options(m, "SslOptions")
    {}
  };
}

void py_monero_register_common(py::module_& m) {
  PyMoneroCommonTypes types(m);
}

namespace {

  template <typename T> struct is_shared_ptr : std::false_type {};
  template <typename T> struct is_shared_ptr<std::shared_ptr<T>> : std::true_type {};

  // The iterator of bind_vector is a pair of iterators of C++: a vector that is emptied or that grows while a loop runs leaves it pointing to
  // freed memory (a segmentation fault, or the bytes of the heap as the next element). A list does not have it, a loop asks for the item at
  // its index while there is one. The same here: the iterator keeps the vector and the index, and looks at the size of the vector at each step
  template <typename Vector>
  struct index_iterator_state {
    py::object owner;  // the python object of the vector, which the iterator keeps alive
    Vector* vector;
    size_t index = 0;
    bool done = false; // an iterator that ended stays ended, as the one of a list, though the vector grows later
  };

  template <typename Vector, typename Class_>
  Class_& safe_iteration(Class_&& cl) {
    using State = index_iterator_state<Vector>;
    // registered once for each vector, without a name in the module, as the iterators of pybind11 are
    if (!py::detail::get_type_info(typeid(State), false)) {
      py::class_<State>(py::handle(), "iterator", py::module_local())
        .def("__iter__", [](State& state) -> State& { return state; })
        .def("__next__", [](State& state) -> py::object {
          if (state.done || state.index >= state.vector->size()) {
            state.done = true;
            throw py::stop_iteration();
          }
          // as the item of the vector: a reference to it, which the python object of the vector keeps alive
          return py::cast((*state.vector)[state.index++], py::return_value_policy::reference_internal, state.owner);
        });
    }
    cl.def("__iter__", [](const py::object& self) { return State{self, &py::cast<Vector&>(self)}; }, py::prepend());
    return cl;
  }

  // extend() of bind_vector inserts the range of the argument in the vector, which is not allowed to be a range of the same vector: it
  // reserves, the elements move, and the ones that are copied are not the ones that were there. The vector that comes in is copied first
  template <typename Vector, typename Class_>
  Class_& extend_with_itself(Class_&& cl) {
    cl.def("extend", [](Vector& v, const Vector& source) {
      Vector items(source);
      v.insert(v.end(), items.begin(), items.end());
    }, py::arg("L"), "Extend the list by appending all elements of the given list", py::prepend());
    return cl;
  }

  // the vectors of the objects of the model do not take None: it would be a null shared_ptr in them, and monero-cpp dereferences what they
  // hold. It is a TypeError wherever an element comes in, as it is for an argument that is not optional: the constructor from an iterable,
  // append, extend, insert and the assignment of an item. The overloads of bind_vector take None, so these go before them: one that takes
  // only None for the methods of one element, and one that takes the iterable and checks each element for the two that take several
  template <typename Vector, typename Class_>
  void reject_none(Class_ cl) {
    using T = typename Vector::value_type;
    using DiffType = typename Vector::difference_type;
    constexpr const char* message = "the elements of a vector must not be None";

    auto elements = [](const py::iterable& it) {
      Vector items;
      items.reserve(py::len_hint(it));
      for (py::handle h : it) {
        if (h.is_none()) throw py::type_error(message);
        items.push_back(h.cast<T>());
      }
      return items;
    };

    cl.def(py::init([elements](const py::iterable& it) {
      return new Vector(elements(it));
    }), py::prepend());
    // the elements are all checked before one is added, so a list with None in it does not extend the vector halfway, and extending a
    // vector with itself does not loop
    cl.def("extend", [elements](Vector& v, const py::iterable& it) {
      Vector items = elements(it);
      v.insert(v.end(), items.begin(), items.end());
    }, py::arg("L"), "Extend the list by appending all elements of the given list", py::prepend());
    cl.def("append", [](Vector&, const py::none&) { throw py::type_error(message); }, py::arg("x"), "Add an item to the end of the list", py::prepend());
    cl.def("insert", [](Vector&, DiffType, const py::none&) { throw py::type_error(message); }, py::arg("i"), py::arg("x"), "Insert an item at a given position.", py::prepend());
    cl.def("__setitem__", [](Vector&, DiffType, const py::none&) { throw py::type_error(message); }, py::prepend());
  }

  // the vectors of the objects of the model compare them by value with their __eq__, like a list and like contains() and equals() of
  // monero-java: bind_vector compares their shared_ptr, so an object equal to one of the vector would not be in it. != is derived from
  // __eq__ once bind_vector's is removed. The ones of shared_ptr do not take None either, see reject_none()
  template <typename Vector, typename Class_>
  void compare_by_value(Class_ cl) {
    if constexpr (is_shared_ptr<typename Vector::value_type>::value) reject_none<Vector>(cl);
    safe_iteration<Vector>(cl);
    py::dict attrs = cl.attr("__dict__");
    for (const char* name : {"__contains__", "count", "remove", "__eq__", "__ne__"}) {
      if (attrs.contains(name)) py::delattr(cl, name); // the vectors of a class without == do not have them
    }
    // The __eq__ of the object that is looked for is python, and it can change the vector: they look in a copy of it, as a list that the
    // comparisons of its items can change is not walked with iterators either
    cl.def("__contains__", [](const Vector& vector, const py::object& x) {
      const Vector v(vector);
      // the same object first, which does not serialize, as with the back references: tx in tx.block.txs. Only here: index() and
      // remove() take the first equal object and count() all of them, which the same object found first would change
      using Item = typename Vector::value_type;
      if constexpr (is_shared_ptr<Item>::value) {
        using Element = typename Item::element_type;
        if (py::isinstance<Element>(x)) {
          const Element* ptr = x.cast<const Element*>();
          for (const auto& item : v) if (item.get() == ptr) return true;
        }
      }
      for (const auto& item : v) if (py::cast(item).equal(x)) return true;
      return false;
    }, py::arg("x"), "Return true the container contains an object equal to ``x``");
    cl.def("count", [](const Vector& vector, const py::object& x) {
      const Vector v(vector);
      size_t count = 0;
      for (const auto& item : v) if (py::cast(item).equal(x)) count++;
      return count;
    }, py::arg("x"), "Return the number of objects equal to ``x``");
    cl.def("index", [](const Vector& v, const py::object& x) {
      for (size_t i = 0; i < v.size(); i++) if (py::cast(v[i]).equal(x)) return i;
      throw py::value_error("x not in vector");
    }, py::arg("x"), "Return the index of the first object equal to ``x``");
    cl.def("remove", [](Vector& v, const py::object& x) {
      const Vector items(v);
      for (size_t i = 0; i < items.size(); i++) {
        if (!py::cast(items[i]).equal(x)) continue;
        // by then the vector can be another one: what goes is what is at that place, if there is anything
        if (i >= v.size()) throw py::value_error("x not in vector");
        v.erase(v.begin() + static_cast<typename Vector::difference_type>(i));
        return;
      }
      throw py::value_error("x not in vector");
    }, py::arg("x"), "Remove the first object equal to ``x``");
    cl.def("__eq__", [](const Vector& v, const py::object& other) -> py::object {
      // equal to a vector of the same type or to a list with equal objects in the same order
      if (!py::isinstance<Vector>(other) && !py::isinstance<py::list>(other)) return py::reinterpret_borrow<py::object>(Py_NotImplemented);
      py::sequence seq = py::reinterpret_borrow<py::sequence>(other);
      if (seq.size() != v.size()) return py::bool_(false);
      for (size_t i = 0; i < v.size(); i++) if (!py::cast(v[i]).equal(seq[i])) return py::bool_(false);
      return py::bool_(true);
    }, py::arg("other"), py::is_operator());
  }
}

void py_monero_bind_vectors_and_maps(py::module_& m) {

  extend_with_itself<VectorInt>(safe_iteration<VectorInt>(py::bind_vector<VectorInt>(m, "VectorInt")
    .def("copy", [](const VectorInt& v) {
        return VectorInt(v);
    })));
  extend_with_itself<VectorUint8>(safe_iteration<VectorUint8>(py::bind_vector<VectorUint8>(m, "VectorUint8")
    .def("copy", [](const VectorUint8& v) {
        return VectorUint8(v);
    })));
  extend_with_itself<VectorUint32>(safe_iteration<VectorUint32>(py::bind_vector<VectorUint32>(m, "VectorUint32")
    .def("copy", [](const VectorUint32& v) {
        return VectorUint32(v);
    })));
  extend_with_itself<VectorUint64>(safe_iteration<VectorUint64>(py::bind_vector<VectorUint64>(m, "VectorUint64")
    .def("copy", [](const VectorUint64& v) {
        return VectorUint64(v);
    })));
  extend_with_itself<VectorString>(safe_iteration<VectorString>(py::bind_vector<VectorString>(m, "VectorString")
    .def("copy", [](const VectorString& v) {
        return VectorString(v);
    })));
  compare_by_value<std::vector<std::shared_ptr<monero_account_tag>>>(py::bind_vector<std::vector<std::shared_ptr<monero_account_tag>>>(m, "VectorMoneroAccountTagPtr")
    .def("copy", [](const std::vector<std::shared_ptr<monero_account_tag>>& v) {
        return std::vector<std::shared_ptr<monero_account_tag>>(v);
    }));
  compare_by_value<std::vector<std::shared_ptr<monero_block>>>(py::bind_vector<std::vector<std::shared_ptr<monero_block>>>(m, "VectorMoneroBlock")
    .def("copy", [](const std::vector<std::shared_ptr<monero_block>>& v) {
        return std::vector<std::shared_ptr<monero_block>>(v);
    }));
  compare_by_value<std::vector<std::shared_ptr<monero_block_header>>>(py::bind_vector<std::vector<std::shared_ptr<monero_block_header>>>(m, "VectorMoneroBlockHeader")
    .def("copy", [](const std::vector<std::shared_ptr<monero_block_header>>& v) {
        return std::vector<std::shared_ptr<monero_block_header>>(v);
    }));
  compare_by_value<VectorMoneroTx>(py::bind_vector<VectorMoneroTx>(m, "VectorMoneroTx")
    .def("sort", [](VectorMoneroTx &v) {
        std::sort(v.begin(), v.end(), monero_tx_height_comparator());
    })
    .def("copy", [](const VectorMoneroTx& v) {
        return VectorMoneroTx(v);
    }));
  compare_by_value<VectorMoneroTxWallet>(py::bind_vector<VectorMoneroTxWallet>(m, "VectorMoneroTxWallet")
    .def("sort", [](VectorMoneroTxWallet &v) {
        std::sort(v.begin(), v.end(), monero_tx_height_comparator());
    })
    .def("copy", [](const VectorMoneroTxWallet& v) {
        return VectorMoneroTxWallet(v);
    }));
  compare_by_value<std::vector<std::shared_ptr<monero_output>>>(py::bind_vector<std::vector<std::shared_ptr<monero_output>>>(m, "VectorMoneroOutput")
    .def("copy", [](const std::vector<std::shared_ptr<monero_output>>& v) {
        return std::vector<std::shared_ptr<monero_output>>(v);
    }));
  compare_by_value<std::vector<std::shared_ptr<monero_output_wallet>>>(py::bind_vector<std::vector<std::shared_ptr<monero_output_wallet>>>(m, "VectorMoneroOutputWallet")
    .def("copy", [](const std::vector<std::shared_ptr<monero_output_wallet>>& v) {
        return std::vector<std::shared_ptr<monero_output_wallet>>(v);
    }));
  compare_by_value<std::vector<std::shared_ptr<monero_transfer>>>(py::bind_vector<std::vector<std::shared_ptr<monero_transfer>>>(m, "VectorMoneroTransfer")
    .def("copy", [](const std::vector<std::shared_ptr<monero_transfer>>& v) {
        return std::vector<std::shared_ptr<monero_transfer>>(v);
    }));
  compare_by_value<VectorMoneroIncomingTransfer>(py::bind_vector<VectorMoneroIncomingTransfer>(m, "VectorMoneroIncomingTransfer")
    .def("sort", [](VectorMoneroIncomingTransfer &v) {
        std::sort(v.begin(), v.end(), monero_incoming_transfer_comparator());
    })
    .def("copy", [](const VectorMoneroIncomingTransfer& v) {
        return VectorMoneroIncomingTransfer(v);
    }));
  compare_by_value<VectorMoneroOutgoingTransfer>(py::bind_vector<VectorMoneroOutgoingTransfer>(m, "VectorMoneroOutgoingTransfer")
    .def("copy", [](const VectorMoneroOutgoingTransfer& v) {
        return VectorMoneroOutgoingTransfer(v);
    }));
  compare_by_value<VectorMoneroSubaddress>(py::bind_vector<VectorMoneroSubaddress>(m, "VectorMoneroSubaddress")
    .def("copy", [](const VectorMoneroSubaddress& v) {
        return VectorMoneroSubaddress(v);
    }));
  compare_by_value<VectorMoneroDestination>(py::bind_vector<VectorMoneroDestination>(m, "VectorMoneroDestination")
    .def("copy", [](const VectorMoneroDestination& v) {
        return VectorMoneroDestination(v);
    }));

  // the vector of key images and the map of uint64 are not bound: they go to python as a list and a dict, which stl.h converts. Bound
  // without being declared opaque, as they were, every method of them called the caster of stl.h, which called the method again
  py::implicitly_convertible<py::iterable, VectorInt>();
  py::implicitly_convertible<py::iterable, VectorUint8>();
  py::implicitly_convertible<py::iterable, VectorUint32>();
  py::implicitly_convertible<py::iterable, VectorUint64>();
  py::implicitly_convertible<py::iterable, std::vector<std::string>>();
  py::implicitly_convertible<py::iterable, std::vector<std::shared_ptr<monero_account_tag>>>();
  py::implicitly_convertible<py::iterable, std::vector<std::shared_ptr<monero_block>>>();
  py::implicitly_convertible<py::iterable, std::vector<std::shared_ptr<monero_block_header>>>();
  py::implicitly_convertible<py::iterable, VectorMoneroTx>();
  py::implicitly_convertible<py::iterable, VectorMoneroTxWallet>();
  py::implicitly_convertible<py::iterable, std::vector<std::shared_ptr<monero_output>>>();
  py::implicitly_convertible<py::iterable, std::vector<std::shared_ptr<monero_output_wallet>>>();
  py::implicitly_convertible<py::iterable, std::vector<std::shared_ptr<monero_transfer>>>();
  py::implicitly_convertible<py::iterable, VectorMoneroIncomingTransfer>();
  py::implicitly_convertible<py::iterable, std::vector<std::shared_ptr<monero_outgoing_transfer>>>();
  py::implicitly_convertible<py::iterable, std::vector<monero_subaddress>>();
  py::implicitly_convertible<py::iterable, std::vector<std::shared_ptr<monero_destination>>>();

}

void py_monero_bind_errors_and_enums(py::module_& m) {
  // monero_error, raised as MoneroError: register_exception also translates it, py::exception only made the type. A RuntimeError, as the
  // other errors of c++ are, so that the code that catches RuntimeError catches it as before
  py::register_exception<monero_error>(m, "MoneroError", PyExc_RuntimeError);

  // python subclass
  py::exec(R"(
  class MoneroRpcError(MoneroError):
      def __init__(self, message, code=-1):
          super().__init__(message)
          self.code = code
  )", m.attr("__dict__"));

  py::register_exception_translator([](std::exception_ptr p) {
    try {
      if (p) std::rethrow_exception(p);
    }
    catch (const monero_rpc_error& e) {
      py::object cls = py::module_::import("monero").attr("MoneroRpcError");
      py::object exc = cls(e.what(), e.code);
      PyErr_SetObject(cls.ptr(), exc.ptr());
    }
  });

  // enum monero_network_type
  py::enum_<monero_network_type>(m, "MoneroNetworkType")
    .value("MAINNET", monero_network_type::MAINNET)
    .value("TESTNET", monero_network_type::TESTNET)
    .value("STAGENET", monero_network_type::STAGENET);

  // enum monero_connection_type
  py::enum_<monero_connection_type>(m, "MoneroConnectionType")
    .value("INVALID", monero_connection_type::INVALID)
    .value("IPV4", monero_connection_type::IPV4)
    .value("IPV6", monero_connection_type::IPV6)
    .value("TOR", monero_connection_type::TOR)
    .value("I2P", monero_connection_type::I2P);

  // enum monero_key_image_spent_status
  py::enum_<monero_key_image_spent_status>(m, "MoneroKeyImageSpentStatus")
    .value("NOT_SPENT", monero_key_image_spent_status::NOT_SPENT)
    .value("CONFIRMED", monero_key_image_spent_status::CONFIRMED)
    .value("TX_POOL", monero_key_image_spent_status::TX_POOL);

  // enum address_type
  py::enum_<monero_address_type>(m, "MoneroAddressType")
    .value("PRIMARY_ADDRESS", monero_address_type::PRIMARY_ADDRESS)
    .value("INTEGRATED_ADDRESS", monero_address_type::INTEGRATED_ADDRESS)
    .value("SUBADDRESS", monero_address_type::SUBADDRESS);

  // enum monero_tx_priority
  py::enum_<monero_tx_priority>(m, "MoneroTxPriority")
    .value("DEFAULT", monero_tx_priority::DEFAULT)
    .value("UNIMPORTANT", monero_tx_priority::UNIMPORTANT)
    .value("NORMAL", monero_tx_priority::NORMAL)
    .value("ELEVATED", monero_tx_priority::ELEVATED);

  // enum monero_message_signature_type
  py::enum_<monero_message_signature_type>(m, "MoneroMessageSignatureType")
    .value("SIGN_WITH_SPEND_KEY", monero_message_signature_type::SIGN_WITH_SPEND_KEY)
    .value("SIGN_WITH_VIEW_KEY", monero_message_signature_type::SIGN_WITH_VIEW_KEY);

}

namespace {

// serialize() of a connection, and of a config that has one as its server, takes the mutex of the connection, which a request in another thread
// holds until the server answers: they wait for it without the GIL, as the getters of its state do, or the other threads of python all wait for
// that request, and a server in this process cannot answer it. The other structs are serialized with it: a thread that changes one while another
// serializes it would be a race
// TODO monero-cpp: the same as the getters of the state below, invoke_post() holds m_mutex during the whole request. Copy what the request needs
// under the lock and do the I/O outside of it, and the wait (and this function) is gone
std::string serialize_waiting_without_gil(const serializable_struct& s) {
  if (dynamic_cast<const monero_rpc_connection*>(&s) == nullptr && dynamic_cast<const monero_wallet_config*>(&s) == nullptr) return s.serialize();
  try {
    py::gil_scoped_release release;
    return s.serialize();
  } catch (const monero_error&) {
    throw;
  } catch (const std::exception& e) {
    throw monero_error(e.what());
  }
}

}

void py_monero_bind_common(py::module_& m) {
  PyMoneroCommonTypes t;

  // serializable_struct
  t.py_serializable_struct
    // serialize(), == and repr() wait for the mutex of a connection, or of the one that a config has as its server, without the GIL
    .def("serialize", [](serializable_struct& self) {
      MONERO_CATCH_AND_RETHROW(serialize_waiting_without_gil(self));
    })
    .def("__eq__", [](const py::object& self, const py::object& other) -> py::object {
      // structs of the same type are equal if they serialize the same, without their back references like monero-java
      if (!py::type::of(self).is(py::type::of(other))) return py::reinterpret_borrow<py::object>(Py_NotImplemented);
      MONERO_CATCH_AND_RETHROW(py::bool_(serialize_waiting_without_gil(self.cast<const serializable_struct&>()) == serialize_waiting_without_gil(other.cast<const serializable_struct&>())));
    }, py::arg("other"), py::is_operator())
    .def("__repr__", [](const py::object& self) {
      MONERO_CATCH_AND_RETHROW(PyGenUtils::repr(self, serialize_waiting_without_gil(self.cast<const serializable_struct&>())));
    });

  // monero_rpc_payment_info
  def_keyword_init(t.py_monero_rpc_payment_info, monero_rpc_payment_info_keywords());
  t.py_monero_rpc_payment_info
    .def_static("deserialize", [](const std::string& json) {
      MONERO_CATCH_AND_RETHROW(monero_rpc_payment_info::deserialize(json));
    }, py::arg("json"))
    .def_readwrite("credits", &monero_rpc_payment_info::m_credits)
    .def_readwrite("top_block_hash", &monero_rpc_payment_info::m_top_block_hash);

  // monero_ssl_options
  def_keyword_init(t.py_monero_ssl_options,
    keyword("ssl_private_key_path", &ssl_options::m_ssl_private_key_path),
    keyword("ssl_certificate_path", &ssl_options::m_ssl_certificate_path),
    keyword("ssl_ca_file", &ssl_options::m_ssl_ca_file),
    keyword("ssl_allowed_fingerprints", &ssl_options::m_ssl_allowed_fingerprints),
    keyword("ssl_allow_any_cert", &ssl_options::m_ssl_allow_any_cert));
  t.py_monero_ssl_options
    .def_static("deserialize", [](const std::string& json) {
      MONERO_CATCH_AND_RETHROW(ssl_options::deserialize(json));
    }, py::arg("json"))
    .def_readwrite("ssl_private_key_path", &ssl_options::m_ssl_private_key_path)
    .def_readwrite("ssl_certificate_path", &ssl_options::m_ssl_certificate_path)
    .def_readwrite("ssl_ca_file", &ssl_options::m_ssl_ca_file)
    .def_readwrite("ssl_allowed_fingerprints", &ssl_options::m_ssl_allowed_fingerprints)
    .def_readwrite("ssl_allow_any_cert", &ssl_options::m_ssl_allow_any_cert);

  // monero_rpc_connection
  t.py_monero_rpc_connection
    .def(py::init<const std::string&, const std::string&, const::std::string&, const std::string&, const std::string&, int, const boost::optional<uint32_t>&>(), py::arg("uri") = "", py::arg("username") = "", py::arg("password") = "", py::arg("proxy_uri") = "", py::arg("zmq_uri") = "", py::arg("priority") = 0, py::arg("timeout_ms") = py::none())
    .def(py::init<const monero_rpc_connection&>(), py::arg("rpc"))
    .def_static("compare", [](int p1, int p2) {
      MONERO_CATCH_AND_RETHROW(monero_rpc_connection::compare(p1, p2));
    }, py::arg("p1"), py::arg("p2"))
    .def_static("deserialize", [](const std::string& json) {
      MONERO_CATCH_AND_RETHROW(monero_rpc_connection::deserialize(json));
    }, py::arg("json"))
    .def("__eq__", [](const monero_rpc_connection& self, const py::object& other) -> py::object {
      // compare the config of the connections like monero-java, not their state
      if (!py::isinstance<monero_rpc_connection>(other)) return py::reinterpret_borrow<py::object>(Py_NotImplemented);
      const monero_rpc_connection& connection = other.cast<const monero_rpc_connection&>();
      return py::bool_(self.m_uri == connection.m_uri && self.m_username == connection.m_username && self.m_password == connection.m_password && self.m_proxy_uri == connection.m_proxy_uri && self.m_zmq_uri == connection.m_zmq_uri && self.m_ssl_verify == connection.m_ssl_verify);
    }, py::arg("other"), py::is_operator())
    .def("__repr__", [](const py::object& self) {
      // the password, and the credentials that the uris have in front of the host. Serialized without the GIL, as the connection takes
      // its mutex, which a request in another thread holds until the server answers
      // TODO monero-cpp: the same as the getters of the state below, the mutex held during the request
      const monero_rpc_connection& connection = self.cast<const monero_rpc_connection&>();
      std::string json;
      try {
        py::gil_scoped_release release;
        json = PyGenUtils::serialize_redacted(connection, {"password"}, {"uri", "proxyUri", "zmqUri"});
      } catch (const monero_error&) {
        throw;
      } catch (const std::exception& e) {
        throw monero_error(e.what());
      }
      return PyGenUtils::repr(self, json);
    })
    .def_property("uri",
      [](const monero_rpc_connection& self) { return self.m_uri; },
      [](monero_rpc_connection& self, const boost::optional<std::string>& val) {
        // normalize uri
        if (val != boost::none && !val->empty()) {
          self.m_uri = val;
        } else self.m_uri = boost::none;
      })
    .def_readonly("username", &monero_rpc_connection::m_username)
    .def_readonly("password", &monero_rpc_connection::m_password)
    .def_property_readonly("response_time",
      [](const monero_rpc_connection& self) { return self.m_response_time; })
    .def_property("proxy_uri",
      [](const monero_rpc_connection& self) { return self.m_proxy_uri; },
      [](monero_rpc_connection& self, const boost::optional<std::string>& val) {
        // normalize proxy uri
        if (val != boost::none && !val->empty()) {
          self.m_proxy_uri = val;
        } else self.m_proxy_uri = boost::none;
      })
    .def_property("zmq_uri",
      [](const monero_rpc_connection& self) { return self.m_zmq_uri; },
      [](monero_rpc_connection& self, const boost::optional<std::string>& val) {
        // normalize zmq uri
        if (val != boost::none && !val->empty()) {
          self.m_zmq_uri = val;
        } else self.m_zmq_uri = boost::none;
      })
    .def_property("priority",
      [](const monero_rpc_connection& self) { return self.m_priority; },
      [](monero_rpc_connection& self, int val) { self.m_priority = val; })
    .def_property("timeout_ms",
      [](const monero_rpc_connection& self) { return self.m_timeout_ms; },
      [](monero_rpc_connection& self, const boost::optional<uint32_t>& val) { self.m_timeout_ms = val; })
    .def_property("ssl_verify",
      [](const monero_rpc_connection& self) { return self.m_ssl_verify; },
      [](monero_rpc_connection& self, bool val) { self.m_ssl_verify = val; })
    .def("set_attribute", [](monero_rpc_connection& self, const std::string& key, const std::string& value) {
      MONERO_CATCH_AND_RETHROW(self.set_attribute(key, value));
    }, py::arg("key"), py::arg("value"))
    .def("get_attribute", [](const monero_rpc_connection& self, const std::string& key) {
      MONERO_CATCH_AND_RETHROW(self.get_attribute(key));
    }, py::arg("key"))
    .def("set_credentials", [](monero_rpc_connection& self, const std::string& username, const std::string& password) {
      MONERO_CATCH_AND_RETHROW(self.set_credentials(username, password));
    }, py::arg("username"), py::arg("password"), py::call_guard<py::gil_scoped_release>())
    // the getters of the state take the mutex of the connection, which a request in another thread holds until the server answers: they wait
    // for it without the GIL, or the threads of python all wait for that request, and a server in this process cannot answer it
    // TODO monero-cpp: invoke_post() of monero_rpc_connection holds m_mutex during the whole request, up to the timeout (3 minutes by default),
    // so these getters wait for it. Copy what the request needs under the lock and do the I/O outside of it, and the wait (and this guard) is gone
    .def("is_onion", [](const monero_rpc_connection& self) {
      MONERO_CATCH_AND_RETHROW(self.is_onion());
    }, py::call_guard<py::gil_scoped_release>())
    .def("is_i2p", [](const monero_rpc_connection& self) {
      MONERO_CATCH_AND_RETHROW(self.is_i2p());
    }, py::call_guard<py::gil_scoped_release>())
    .def("is_online", [](const monero_rpc_connection& self) {
      MONERO_CATCH_AND_RETHROW(self.is_online());
    }, py::call_guard<py::gil_scoped_release>())
    .def("is_authenticated", [](const monero_rpc_connection& self) {
      MONERO_CATCH_AND_RETHROW(self.is_authenticated());
    }, py::call_guard<py::gil_scoped_release>())
    .def("is_connected", [](const monero_rpc_connection& self) {
      MONERO_CATCH_AND_RETHROW(self.is_connected());
    }, py::call_guard<py::gil_scoped_release>())
    .def("check_connection", [](monero_rpc_connection& self, const boost::optional<uint32_t>& timeout_ms) {
      MONERO_CATCH_AND_RETHROW(self.check_connection(timeout_ms));
    }, py::arg("timeout_ms") = py::none(), py::call_guard<py::gil_scoped_release>())
    // the parameters are serialized with the GIL held, then the request runs without it, so that the requests of other threads and a
    // server in this process run meanwhile. The JSON responses are parsed from their raw body with python's json
    .def("send_json_request", [](monero_rpc_connection& self, const std::string &method, const boost::optional<py::object>& parameters, const boost::optional<uint32_t>& timeout_ms) {
      monero_rpc_request request(method, std::make_shared<PyMoneroRequestParams>(parameters));
      std::string body;
      {
        py::gil_scoped_release release;
        body = self.invoke_post("/json_rpc", request.serialize(), timeout_ms);
      }
      return PyGenUtils::parse_rpc_response(body, method, "/json_rpc", true);
    }, py::arg("method"), py::arg("parameters") = py::none(), py::arg("timeout_ms") = py::none())
    .def("send_path_request", [](monero_rpc_connection& self, const std::string &method, const boost::optional<py::object>& parameters, const boost::optional<uint32_t>& timeout_ms) {
      if (method.empty()) throw monero_error("No RPC method set in path request");
      monero_rpc_request request(method, std::make_shared<PyMoneroRequestParams>(parameters), false);
      std::string uri = "/" + method;
      std::string body;
      {
        py::gil_scoped_release release;
        body = self.invoke_post(uri, request.serialize(), timeout_ms);
      }
      return PyGenUtils::parse_rpc_response(body, method, uri, false);
    }, py::arg("method"), py::arg("parameters") = py::none(), py::arg("timeout_ms") = py::none())
    .def("send_binary_request", [](monero_rpc_connection& self, const std::string &method, const boost::optional<py::object>& parameters, const boost::optional<uint32_t>& timeout_ms) {
      monero_rpc_request request(method, std::make_shared<PyMoneroRequestParams>(parameters), false);
      monero_rpc_response response;
      {
        py::gil_scoped_release release;
        response = self.send_binary_request(request, timeout_ms);
      }
      boost::optional<py::bytes> result;

      if (response.m_binary != boost::none && !response.m_binary->empty()) {
        result = py::bytes(response.m_binary.get());
      }
      // convert binary string to py::bytes
      return result;
    }, py::arg("method"), py::arg("parameters") = py::none(), py::arg("timeout_ms") = py::none());
}
