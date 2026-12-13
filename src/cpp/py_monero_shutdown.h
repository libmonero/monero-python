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

// The calls of the listeners of python that the threads of C++ make while the interpreter exits.
//
// A wallet or a daemon polls in a thread of C++ that calls its listeners, which takes the GIL. When the interpreter finalizes, a thread that
// takes the GIL after that ends with pthread_exit, which unwinds its stack with an exception that nothing may swallow, and the loop of the
// poller of monero-cpp has a catch (...) that does: glibc then aborts the process with "FATAL: exception not rethrown", a crash at the end of
// a script that worked. It happens when a notification is on its way to python as the interpreter exits.
//
// An atexit handler runs before the interpreter finalizes, with the GIL (see close_all() in py_monero_listeners.h). It stops the calls to python:
// the listeners that are notified from then on do nothing, and it lets go of the GIL until the ones that were already on their way have
// finished, so that no thread is waiting for it when the interpreter finalizes.
//
// TODO monero-cpp: thread_poller::run_poll_loop() (gen_utils.cpp) catches everything around poll(), which swallows the exception of pthread_exit
// (abi::__forced_unwind). Rethrow it there, and on that path clear m_poll_loop_running and notify m_lifecycle_cv as the end of the loop does: a
// thread that is ended without it leaves the poller marked as running, and what waits for the loop (set_is_polling(false), the destructor) waits
// for good. Not tried. With that, a poller that calls python after the interpreter finalized would end quietly, and this file, close_all() and
// the guards of the listeners may not be needed.
#include <pybind11/pybind11.h>

#include <atomic>
#include <chrono>
#include <thread>

namespace py_shutdown {

namespace py = pybind11;

inline std::atomic<bool> closing{false};
inline std::atomic<int> calls{0};  // the calls that are on their way into python, or in it

// A call of a listener of python, which a thread of C++ makes. It is allowed unless the interpreter is exiting, and the exit waits for it.
// The count goes up before the flag is read, and the exit sets the flag before it reads the count: a call that is not counted sees the flag.
class listener_call {
public:
  listener_call() {
    calls.fetch_add(1);
    m_allowed = !closing.load();
    if (!m_allowed) calls.fetch_sub(1);
  }
  ~listener_call() {
    if (m_allowed) calls.fetch_sub(1);
  }
  listener_call(const listener_call&) = delete;
  listener_call& operator=(const listener_call&) = delete;

  explicit operator bool() const { return m_allowed; }

private:
  bool m_allowed;
};

// the longest that the exit waits for the calls that were on their way: a listener that does not return does not keep the process from exiting
inline constexpr std::chrono::seconds max_wait{5};

// Stops the calls to python, and waits for the ones that were on their way. Called with the GIL
inline void stop_calls() {
  closing.store(true);
  py::gil_scoped_release release;
  const auto deadline = std::chrono::steady_clock::now() + max_wait;
  while (calls.load() > 0 && std::chrono::steady_clock::now() < deadline) std::this_thread::sleep_for(std::chrono::milliseconds(1));
}

}  // namespace py_shutdown
