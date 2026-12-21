package bottlesong

import (
	"fmt"
	"strings"
)

// numbers holds the spelled-out counts, indexed by the number of bottles.
// Index zero is "no", used by the last line of the final verse.
var numbers = []string{
	"no", "one", "two", "three", "four", "five",
	"six", "seven", "eight", "nine", "ten",
}

func Recite(startBottles, takeDown int) []string {
	// Four lines per verse, plus a blank separator line between verses.
	lyrics := make([]string, 0, takeDown*5)

	for i, bottles := 0, startBottles; i < takeDown; i, bottles = i+1, bottles-1 {
		if i > 0 {
			lyrics = append(lyrics, "")
		}

		lyrics = append(lyrics,
			fmt.Sprintf("%s green %s hanging on the wall,", capitalize(numbers[bottles]), bottlesWord(bottles)),
			fmt.Sprintf("%s green %s hanging on the wall,", capitalize(numbers[bottles]), bottlesWord(bottles)),
			"And if one green bottle should accidentally fall,",
			fmt.Sprintf("There'll be %s green %s hanging on the wall.", numbers[bottles-1], bottlesWord(bottles-1)),
		)
	}

	return lyrics
}

// bottlesWord returns "bottle" for a single bottle and "bottles" otherwise.
func bottlesWord(count int) string {
	if count == 1 {
		return "bottle"
	}

	return "bottles"
}

// capitalize upper-cases the first letter of s.
func capitalize(s string) string {
	if s == "" {
		return s
	}

	return strings.ToUpper(s[:1]) + s[1:]
}
