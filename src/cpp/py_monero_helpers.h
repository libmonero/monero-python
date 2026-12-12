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

// What every source of the bindings includes: the types of the model and of the rpc, whose opaque containers have to be declared before
// any code that casts them, and a few helpers. The classes of each part of the module (common, daemon, wallet and utils) are registered
// and bound by the sources of that part, which only include the headers of their own classes.
#include "common/py_monero_common.h"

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

// pybind11 passes the None of python as a null shared_ptr, and monero-cpp dereferences what it is given. It only refuses it for an
// argument that has a py::arg(...).none(false), so a method that has none, as copy() and its self, checks it with this: MoneroTx.copy(None)
template <typename T>
const std::shared_ptr<T>& require_self(const std::shared_ptr<T>& self) {
  if (!self) throw py::type_error("self must not be None");
  return self;
}

// the same for the elements of a list that is not one of the opaque vectors of the module, which already refuse None, as in
// import_key_images([None]): they are cast one by one as a null shared_ptr
template <typename T>
const std::vector<std::shared_ptr<T>>& require_no_none(const std::vector<std::shared_ptr<T>>& items, const char* name) {
  for (const auto& item : items) {
    if (!item) throw py::type_error(std::string(name) + " must not have None in it");
  }
  return items;
}

// runs a call without the GIL, which is taken again before the caller makes a python object of the result
template <typename Call>
auto call_without_gil(const Call& call) -> decltype(call()) {
  py::gil_scoped_release release;
  return call();
}

/**
 * A class of the module that is registered by the source of its part and bound by it too. A class has to be registered before any
 * method that has it in its signature is bound, or the docstring of the method writes the C++ type, and after its base class. So the
 * registration of every class goes first (py_monero_register_*) and the binding goes after (py_monero_bind_*), and the binding takes
 * the class back, instead of being handed a struct of all of them that would need the headers of every part.
 *
 * Constructed with the module and a name it registers the class, as py::class_ does, and constructed with no arguments it is the class that
 * was registered. The type has to be the same list of template arguments in both: pybind11 only needs it to know the base classes, the
 * alias for the overrides in python and the holder, not to find the class.
 */
template <typename Class>
struct registered_class : public Class {
  using Class::Class;

  registered_class() : Class(py::reinterpret_borrow<Class>(py::type::of<typename Class::type>())) {}
};
