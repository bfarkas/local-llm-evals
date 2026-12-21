#include "bank_account.h"

#include <stdexcept>

namespace Bankaccount {

Bankaccount::Bankaccount() : balance_{0}, closed_{true} {}

Bankaccount::~Bankaccount() {
  std::lock_guard<std::mutex> lock{mutex_};
  closed_ = true;  // a destructor must never throw
}

void Bankaccount::open() {
  std::lock_guard<std::mutex> lock{mutex_};

  if (!closed_) {
    throw std::runtime_error{"cannot open an already open account"};
  }

  closed_ = false;
}

void Bankaccount::deposit(int amount) {
  std::lock_guard<std::mutex> lock{mutex_};

  if (closed_) {
    throw std::runtime_error{"cannot deposit into a closed account"};
  }

  balance_ += amount;
}

int Bankaccount::withdraw(int amount) {
  std::lock_guard<std::mutex> lock{mutex_};

  if (closed_) {
    throw std::runtime_error{"cannot withdraw from a closed account"};
  }

  if (amount > balance_) {
    throw std::runtime_error{"insufficient funds"};
  }

  balance_ -= amount;
  return balance_;
}

int Bankaccount::balance() const {
  std::lock_guard<std::mutex> lock{mutex_};

  if (closed_) {
    throw std::runtime_error{"cannot check the balance of a closed account"};
  }

  return balance_;
}

bool Bankaccount::closed() const {
  std::lock_guard<std::mutex> lock{mutex_};
  return closed_;
}

void Bankaccount::close() {
  std::lock_guard<std::mutex> lock{mutex_};

  if (closed_) {
    throw std::runtime_error{"cannot close an already closed account"};
  }

  closed_ = true;
}

}  // namespace Bankaccount
