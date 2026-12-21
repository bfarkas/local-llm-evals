package bottlesong

import (
	"fmt"
	"strings"
)

var numberWords = []string{
	"zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
}

func Recite(startBottles, takeDown int) []string {
	var lines []string
	for i := 0; i < takeDown; i++ {
		n := startBottles - i
		lines = append(lines, verse(n)...)
	}
	return lines
}

func verse(n int) []string {
	word := numberWords[n]
	bottles := "bottles"
	if n == 1 {
		bottles = "bottle"
	}
	return []string{
		fmt.Sprintf("%s green %s hanging on the wall,", capitalize(word), bottles),
		fmt.Sprintf("%s green %s hanging on the wall,", capitalize(word), bottles),
		"And if one green bottle should accidentally fall,",
		fmt.Sprintf("There'll be %s hanging on the wall.", bottlesPhrase(n-1)),
	}
}

func bottlesPhrase(n int) string {
	if n == 0 {
		return "no green bottles"
	}
	if n == 1 {
		return "one green bottle"
	}
	return fmt.Sprintf("%s green bottles", numberWords[n])
}

func capitalize(s string) string {
	if s == "" {
		return s
	}
	return strings.ToUpper(s[:1]) + s[1:]
}
