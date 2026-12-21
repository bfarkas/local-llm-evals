package bottlesong

import "strings"

var numberWords = []string{
	"", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
}

func Recite(startBottles, takeDown int) []string {
	if takeDown <= 0 || startBottles < 1 {
		return []string{}
	}

	var lines []string
	for i := 0; i < takeDown; i++ {
		n := startBottles - i
		if n < 1 || n >= len(numberWords) {
			break
		}
		if i > 0 {
			lines = append(lines, "")
		}
		lines = append(lines, verseLines(n)...)
	}
	if lines == nil {
		return []string{}
	}
	return lines
}

func verseLines(n int) []string {
	word := strings.ToUpper(numberWords[n][:1]) + numberWords[n][1:]
	bottlesWord := "bottles"
	if n == 1 {
		bottlesWord = "bottle"
	}
	firstLine := word + " green " + bottlesWord + " hanging on the wall,"

	next := n - 1
	var lastLine string
	switch next {
	case 0:
		lastLine = "There'll be no green bottles hanging on the wall."
	case 1:
		lastLine = "There'll be one green bottle hanging on the wall."
	default:
		lastLine = "There'll be " + numberWords[next] + " green bottles hanging on the wall."
	}

	return []string{
		firstLine,
		firstLine,
		"And if one green bottle should accidentally fall,",
		lastLine,
	}
}
