#if !defined(ALLERGIES_H)
#define ALLERGIES_H

#include <unordered_set>
#include <string>

namespace allergies {

class allergy_test {
public:
    explicit allergy_test(unsigned score);
    
    bool is_allergic_to(const std::string& item) const;
    std::unordered_set<std::string> get_allergies() const;
    
private:
    unsigned score;
    static const std::unordered_set<std::string> allergens;
};

}  // namespace allergies

#endif // ALLERGIES_H