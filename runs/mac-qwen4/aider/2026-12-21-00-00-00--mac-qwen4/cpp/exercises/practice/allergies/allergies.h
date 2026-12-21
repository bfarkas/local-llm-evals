#if !defined(ALLERGIES_H)
#define ALLERGIES_H

#include <string>
#include <unordered_set>

namespace allergies {

class Allergies {
public:
    explicit Allergies(unsigned int score);

    bool is_allergic_to(const std::string& item) const;
    std::unordered_set<std::string> get_allergies() const;

private:
    std::unordered_set<std::string> items_;
};

Allergies allergy_test(unsigned int score);

}  // namespace allergies

#endif // ALLERGIES_H
