#if !defined(BANK_ACCOUNT_H)
#define BANK_ACCOUNT_H

#include <mutex>
#include <stdexcept>

namespace Bankaccount {

// A bank account that can safely be used from multiple threads at the same time.
class Bankaccount {
public:
  Bankaccount();
  ~Bankaccount();

  // An account is a unique resource: it cannot be copied.
  Bankaccount(const Bankaccount&) = delete;
  Bankaccount& operator=(const Bankaccount&) = delete;

  // Open the account. Throws std::runtime_error if it is already open.
  void open();

  // Deposit money into the account.
  // Throws std::runtime_error if the account is closed.
  void deposit(int amount);

  // Withdraw money from the account and return the new balance.
  // Throws std::runtime_error if the account is closed or the funds are insufficient.
  int withdraw(int amount);

  // The current balance.
  // Throws std::runtime_error if the account is closed.
  int balance() const;

  // True once the account has been closed.
  bool closed() const;

  // Close the account; any further operation on it will fail.
  // Throws std::runtime_error if the account is already closed.
  void close();

private:
  mutable std::mutex mutex_;  // serialises all access to the account
  int balance_;
  bool closed_;
};

}  // namespace Bankaccount

#endif  // BANK_ACCOUNT_H
