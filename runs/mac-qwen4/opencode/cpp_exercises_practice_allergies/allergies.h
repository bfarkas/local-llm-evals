#if !defined(ALLERGIES_H)
#define ALLERGIES_H

#include <string>
#include <unordered_set>

namespace allergies {

class allergy_test {
public:
    allergy_test(unsigned int test_result);

    bool is_allergic_to(const std::string& allergen) const;
    std::unordered_set<std::string> get_allergies() const;

private:
    unsigned int const result;
};

}  // namespace allergies

#endif  // ALLERGIES_H