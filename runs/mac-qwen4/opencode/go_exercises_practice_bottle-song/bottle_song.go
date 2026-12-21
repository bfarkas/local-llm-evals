package bottlesong

import (
	"fmt"
	"unicode"
)

var numberWords = [...]string{
	"zero", "one", "two", "three", "four",
	"five", "six", "seven", "eight", "nine", "ten",
}

// bottlePhrase returns a lowercase phrase describing n bottles, e.g.
// "one green bottle", "nine green bottles", or "no green bottles".
func bottlePhrase(n int) string {
	if n == 0 {
		return "no green bottles"
	}
	bottles := "bottles"
	if n == 1 {
		bottles = "bottle"
	}
	return numberWords[n] + " green " + bottles
}

// capitalize returns s with its first letter capitalized.
func capitalize(s string) string {
	r := []rune(s)
	r[0] = unicode.ToUpper(r[0])
	return string(r)
}

// Recite recites the lyrics of the "Ten Green Bottles" song, starting with
// startBottles bottles and taking down takeDown of them. Verses are
// separated by an empty string.
func Recite(startBottles, takeDown int) []string {
	var lyrics []string
	for i := 0; i < takeDown; i++ {
		n := startBottles - i
		if i > 0 {
			lyrics = append(lyrics, "")
		}
		count := capitalize(bottlePhrase(n))
		remaining := bottlePhrase(n - 1)
		lyrics = append(lyrics,
			fmt.Sprintf("%s hanging on the wall,", count),
			fmt.Sprintf("%s hanging on the wall,", count),
			"And if one green bottle should accidentally fall,",
			fmt.Sprintf("There'll be %s hanging on the wall.", remaining),
		)
	}
	return lyrics
}
