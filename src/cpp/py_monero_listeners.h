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

// The listeners that a wallet or a daemon holds, as python objects.
//
// The threads of the poller of a wallet or of a daemon call their listeners, so the listener must not be freed while they have it: the owner
// has to keep it alive. py::keep_alive<1, 2>() does it, but it can not let go of the listener: it stays alive as long as its owner, once removed
// too (a loop that adds and removes a listener grows without end, and a listener that has its wallet keeps it alive for good), and the same
// listener added many times is kept as many times.
//
// Here the listeners of an owner are a list that the owner keeps alive as a patient, exactly like keep_alive does with the listener, so it
// lives and dies with the owner in the same order (after the destructor of the C++ object, which waits for the poller). The list is found by
// the owner in a map, which has the pointer and not a reference, and the owner erases its entry when it dies. remove() lets go of the listener
// that is not wanted, and the ones that the owner is not done with stay.
//
// Everything here is called with the GIL held. A listener is released after the call to monero-cpp that removes it, which does not return while
// a callback of the poller is running with it (monero_daemon_rpc and monero_wallet_rpc wait for the callbacks, monero_wallet_full takes the
// mutex that its notifications hold).
#include "py_monero_helpers.h"
#include "py_monero_shutdown.h"

#include <unordered_map>
#include <utility>
#include <vector>

namespace py_listeners {

// the lists of the owners that have one: the key and the list are borrowed, and the owner erases its entry when it is collected
inline std::unordered_map<PyObject*, PyObject*>& lists() {
  // never destroyed: it is used by the weakref callbacks of the owners, until the interpreter finishes
  static auto* map = new std::unordered_map<PyObject*, PyObject*>();
  return *map;
}

// the python object that wraps a C++ object, which is the one that the call came with. pybind11 finds the instance that is registered for
// the pointer instead of making a wrapper that does not own it
template <typename T>
py::object wrapper(T& object) {
  return py::cast(&object, py::return_value_policy::reference);
}

// the list of the listeners of the owner, or a null object when it has none and create is false
inline py::object list_of(const py::handle& owner, bool create) {
  auto& map = lists();
  auto found = map.find(owner.ptr());
  if (found != map.end()) return py::reinterpret_borrow<py::object>(found->second);
  if (!create) return py::object();
  py::list list;
  // the owner holds the list, which is freed with it
  py::detail::keep_alive_impl(owner, list);
  PyObject* key = owner.ptr();
  map[key] = list.ptr();
  try {
    // same as keep_alive does when the owner is not a pybind11 object: the weakref is kept by its own callback
    py::weakref reference(owner, py::cpp_function([key](py::handle self) {
      lists().erase(key);
      self.dec_ref();
    }));
    reference.release();
  } catch (...) {
    map.erase(key);
    throw;
  }
  return std::move(list);
}

// Keeps the listener alive for the owner. Returns false when the owner already had it
inline bool add(const py::handle& owner, const py::handle& listener) {
  py::list list = py::reinterpret_borrow<py::list>(list_of(owner, true));
  for (py::handle item : list) {
    if (item.ptr() == listener.ptr()) return false;
  }
  list.append(listener);
  return true;
}

// Lets go of the listener of the owner, when it has it
inline void remove(const py::handle& owner, const py::handle& listener) {
  py::object list = list_of(owner, false);
  if (!list) return;
  const Py_ssize_t size = PyList_GET_SIZE(list.ptr());
  for (Py_ssize_t i = 0; i < size; i++) {
    if (PyList_GET_ITEM(list.ptr(), i) != listener.ptr()) continue;
    // the listener can be destroyed when the last reference goes, and that runs python code: after the list is done
    py::object released = py::reinterpret_borrow<py::object>(PyList_GET_ITEM(list.ptr(), i));
    if (PyList_SetSlice(list.ptr(), i, i + 1, nullptr) != 0) throw py::error_already_set();
    return;
  }
}

// Lets go of all the listeners of the owner
inline void clear(const py::handle& owner) {
  py::object list = list_of(owner, false);
  if (!list) return;
  // they are let go of when the copy is destroyed, after the list is empty
  py::object released = py::reinterpret_steal<py::object>(PySequence_List(list.ptr()));
  if (!released) throw py::error_already_set();
  if (PyList_SetSlice(list.ptr(), 0, PyList_GET_SIZE(list.ptr()), nullptr) != 0) throw py::error_already_set();
}

// What runs when the interpreter exits, before it finalizes (see py_monero_shutdown.h). The calls of the threads of C++ to python stop, and so do
// their pollers: a poller that kept polling would be running while the process destroys what it uses, as the interpreter no longer holds
// it back by the GIL. The pollers of the owners that have listeners stop with the last of them.
// TODO monero-cpp: a workaround for the poller that swallows the end of its thread, see py_monero_shutdown.h
inline void close_all() {
  py_shutdown::stop_calls();
  std::vector<std::pair<py::object, py::list>> owners;
  for (const auto& entry : lists()) {
    if (PyList_GET_SIZE(entry.second) > 0) {
      // a list of its own, as removing a listener lets it go from the list of the owner
      owners.emplace_back(py::reinterpret_borrow<py::object>(entry.first), py::list(py::reinterpret_borrow<py::object>(entry.second)));
    }
  }
  for (auto& [owner, listeners] : owners) {
    // each owner has its own remove_listener(), and the daemon is the only one that has remove_listeners()
    for (py::handle listener : listeners) {
      try {
        owner.attr("remove_listener")(listener);
      } catch (py::error_already_set& e) {
        e.discard_as_unraisable("remove_listener");
      }
    }
  }
}

inline void register_atexit() {
  py::module_::import("atexit").attr("register")(py::cpp_function([]() { close_all(); }));
}

}  // namespace py_listeners
