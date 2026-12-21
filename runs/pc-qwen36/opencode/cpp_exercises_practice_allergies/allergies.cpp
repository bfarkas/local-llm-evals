#include "allergies.h"
#include <vector>

namespace allergies {

namespace {
    const std::vector<std::pair<std::string, unsigned int>> allergens = {
        {"eggs", 1},
        {"peanuts", 2},
        {"shellfish", 4},
        {"strawberries", 8},
        {"tomatoes", 16},
        {"chocolate", 32},
        {"pollen", 64},
        {"cats", 128}
    };
}

allergy_test::allergy_test(unsigned int score) : score_(score) {}

bool allergy_test::is_allergic_to(const std::string& allergen) const {
    for (const auto& [name, value] : allergens) {
        if (name == allergen) {
            return (score_ & value) != 0;
        }
    }
    return false;
}

std::unordered_set<std::string> allergy_test::get_allergies() const {
    std::unordered_set<std::string> result;
    for (const auto& [name, value] : allergens) {
        if ((score_ & value) != 0) {
            result.emplace(name);
        }
    }
    return result;
}

}  // namespace allergies
