#include "allergies.h"

#include <map>
#include <string>
#include <unordered_set>

namespace allergies {

namespace {

const std::map<std::string, unsigned int> ALLERGENS{
    {"eggs", 1},
    {"peanuts", 2},
    {"shellfish", 4},
    {"strawberries", 8},
    {"tomatoes", 16},
    {"chocolate", 32},
    {"pollen", 64},
    {"cats", 128},
};

}  // namespace

allergy_test::allergy_test(unsigned int test_result) : result(test_result) {}

bool allergy_test::is_allergic_to(const std::string& allergen) const {
    auto it = ALLERGENS.find(allergen);
    if (it == ALLERGENS.end()) {
        return false;
    }
    return (result & it->second) != 0;
}

std::unordered_set<std::string> allergy_test::get_allergies() const {
    std::unordered_set<std::string> allergies;
    for (const auto& entry : ALLERGENS) {
        if ((result & entry.second) != 0) {
            allergies.emplace(entry.first);
        }
    }
    return allergies;
}

}  // namespace allergies