#include "allergies.h"

#include <unordered_map>

namespace allergies {

namespace {

const std::unordered_map<std::string, allergen>& allergen_map() {
    static const std::unordered_map<std::string, allergen> map = {
        {"eggs", allergen::eggs},
        {"peanuts", allergen::peanuts},
        {"shellfish", allergen::shellfish},
        {"strawberries", allergen::strawberries},
        {"tomatoes", allergen::tomatoes},
        {"chocolate", allergen::chocolate},
        {"pollen", allergen::pollen},
        {"cats", allergen::cats}
    };
    return map;
}

}  // namespace

allergy_test::allergy_test(unsigned int score) : m_score(score) {}

bool allergy_test::is_allergic_to(const std::string& item) const {
    auto it = allergen_map().find(item);
    if (it == allergen_map().end()) {
        return false;
    }
    return (m_score & static_cast<unsigned int>(it->second)) != 0;
}

std::unordered_set<std::string> allergy_test::get_allergies() const {
    std::unordered_set<std::string> result;
    for (auto it = allergen_map().begin(); it != allergen_map().end(); ++it) {
        if ((m_score & static_cast<unsigned int>(it->second)) != 0) {
            result.emplace(it->first);
        }
    }
    return result;
}

}  // namespace allergies
