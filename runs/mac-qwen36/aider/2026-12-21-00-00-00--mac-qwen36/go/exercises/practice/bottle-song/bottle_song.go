package bottlesong

import "strings"

var numberWords = []string{
	"no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
}

func bottleCount(n int) string {
	if n == 1 {
		return "bottle"
	}
	return "bottles"
}

func capitalize(s string) string {
	return strings.ToUpper(s[:1]) + s[1:]
}

func Recite(startBottles, takeDown int) []string {
	var result []string
	for i := 0; i < takeDown; i++ {
		n := startBottles - i
		m := n - 1
		current := capitalize(numberWords[n]) + " green " + bottleCount(n) + " hanging on the wall,"
		next := "There'll be " + numberWords[m] + " green " + bottleCount(m) + " hanging on the wall."
		
		result = append(result, current, current, "And if one green bottle should accidentally fall,", next)
		if i < takeDown-1 {
			result = append(result, "")
		}
	}
	return result
}
