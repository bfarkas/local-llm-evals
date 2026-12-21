#include "allergies.h"

#include <unordered_map>

namespace allergies {

namespace {

const std::unordered_map<unsigned int, std::string> allergens = {
    {1, "eggs"},
    {2, "peanuts"},
    {4, "shellfish"},
    {8, "strawberries"},
    {16, "tomatoes"},
    {32, "chocolate"},
    {64, "pollen"},
    {128, "cats"},
};

}  // namespace

Allergies::Allergies(unsigned int score) {
    for (const auto& allergen : allergens) {
        if ((score & allergen.first) != 0) {
            items_.emplace(allergen.second);
        }
    }
}

bool Allergies::is_allergic_to(const std::string& item) const {
    return items_.find(item) != items_.end();
}

std::unordered_set<std::string> Allergies::get_allergies() const {
    return items_;
}

Allergies allergy_test(unsigned int score) {
    return Allergies(score);
}

}  // namespace allergies
