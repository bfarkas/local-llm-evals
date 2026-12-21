#if !defined(BANK_ACCOUNT_H)
#define BANK_ACCOUNT_H

#include <mutex>

namespace Bankaccount {
class Bankaccount {
public:
    void open();
    void close();
    void deposit(long long amount);
    void withdraw(long long amount);
    long long balance() const;

private:
    bool is_open_ = false;
    long long balance_ = 0;
    mutable std::mutex mutex_;
};
}  // namespace Bankaccount

#endif  // BANK_ACCOUNT_H
