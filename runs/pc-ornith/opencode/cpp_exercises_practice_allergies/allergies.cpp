#include "allergies.h"

namespace allergies
{

namespace
{

// Each tested allergen paired with the bit it contributes to the score.
// Any score component above cats (128) is not listed here and is ignored.
struct Allergen
{
    std::string const name;
    unsigned int const value;
};

const Allergen ALLERGENS[] = {
    {"eggs", 1},
    {"peanuts", 2},
    {"shellfish", 4},
    {"strawberries", 8},
    {"tomatoes", 16},
    {"chocolate", 32},
    {"pollen", 64},
    {"cats", 128},
};

constexpr std::size_t const ALLERGEN_COUNT = sizeof(ALLERGENS) / sizeof(ALLERGENS[0]);

} // namespace

allergy_test::allergy_test(unsigned int score) : score_(score) {}

bool allergy_test::is_allergic_to(std::string const& allergen) const
{
    for (std::size_t i = 0; i < ALLERGEN_COUNT; ++i)
    {
        if (ALLERGENS[i].name == allergen)
        {
            return (score_ & ALLERGENS[i].value) != 0;
        }
    }
    // Unknown allergen -> never allergic.
    return false;
}

std::unordered_set<std::string> allergy_test::get_allergies() const
{
    std::unordered_set<std::string> result;
    for (std::size_t i = 0; i < ALLERGEN_COUNT; ++i)
    {
        if (score_ & ALLERGENS[i].value)
        {
            result.emplace(ALLERGENS[i].name);
        }
    }
    return result;
}

allergy_test_result allergy_test(unsigned int score)
{
    return allergy_test(score);
}

} // namespace allergies
