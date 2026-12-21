#include "allergies.h"

namespace allergies {

const std::unordered_set<std::string> allergy_test::allergens = {
    "eggs", "peanuts", "shellfish", "strawberries", "tomatoes", "chocolate", "pollen", "cats"
};

allergy_test::allergy_test(unsigned score) : score(score) {}

bool allergy_test::is_allergic_to(const std::string& item) const {
    // Check if the item is a valid allergen
    if (allergens.find(item) == allergens.end()) {
        return false;
    }
    
    // Get the bit position for this allergen
    size_t pos = allergens.find(item) - allergens.begin();
    unsigned bit_mask = 1 << pos;
    
    // Check if the bit is set in the score
    return (score & bit_mask) != 0;
}

std::unordered_set<std::string> allergy_test::get_allergies() const {
    std::unordered_set<std::string> result;
    
    for (const auto& allergen : allergens) {
        if (is_allergic_to(allergen)) {
            result.emplace(allergen);
        }
    }
    
    return result;
}

}  // namespace allergies