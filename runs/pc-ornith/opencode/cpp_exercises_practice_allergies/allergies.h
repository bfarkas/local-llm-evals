#if !defined(ALLERGIES_H)
#define ALLERGIES_H

#include <string>
#include <unordered_set>

namespace allergies {

class allergy_test {
public:
    explicit allergy_test(unsigned int score);

    bool is_allergic_to(std::string const& allergen) const;
    std::unordered_set<std::string> get_allergies() const;

private:
    unsigned int score_;
};

// A `using` alias so the factory function (named `allergy_test`) can be
// declared/defined with the class as its return type. Without the alias, GCC
// parses the return type as the function name itself at the definition site.
using allergy_test_result = allergy_test;

allergy_test_result allergy_test(unsigned int score);

}  // namespace allergies

#endif // ALLERGIES_H
