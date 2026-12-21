package bottlesong

import "strings"

var numberWords = []string{
	"no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
}

func Recite(startBottles, takeDown int) []string {
	var verses []string
	for i := 0; i < takeDown; i++ {
		bottles := startBottles - i
		if i > 0 {
			verses = append(verses, "")
		}
		verses = append(verses, verse(bottles)...)
	}
	return verses
}

func verse(bottles int) []string {
	currWord := strings.Title(numberWords[bottles])
	nextBottles := bottles - 1
	nextWord := numberWords[nextBottles]

	currBottle := "bottles"
	if bottles == 1 {
		currBottle = "bottle"
	}

	nextBottle := "bottles"
	if nextBottles == 1 {
		nextBottle = "bottle"
	}

	return []string{
		currWord + " green " + currBottle + " hanging on the wall,",
		currWord + " green " + currBottle + " hanging on the wall,",
		"And if one green bottle should accidentally fall,",
		"There'll be " + nextWord + " green " + nextBottle + " hanging on the wall.",
	}
}
