#include "allergies.h"
#include <vector>
#include <utility>

namespace allergies {

const std::vector<std::pair<unsigned int, std::string>> allergen_list = {
    {1, "eggs"},
    {2, "peanuts"},
    {4, "shellfish"},
    {8, "strawberries"},
    {16, "tomatoes"},
    {32, "chocolate"},
    {64, "pollen"},
    {128, "cats"}
};

allergy_test::allergy_test(unsigned int score) : score_(score & 0xFF) {
    for (const auto& [value, name] : allergen_list) {
        if ((score_ & value) != 0) {
            allergens_.emplace(name);
        }
    }
}

bool allergy_test::is_allergic_to(const std::string& allergen) const {
    return allergens_.find(allergen) != allergens_.end();
}

std::vector<std::string> allergy_test::get_allergies() const {
    return {allergens_.begin(), allergens_.end()};
}

}  // namespace allergies
