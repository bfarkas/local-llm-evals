package bottlesong

import "strings"

var words = []string{"no", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"}

func Recite(startBottles, takeDown int) []string {
	var verses []string
	for i := 0; i < takeDown; i++ {
		if i > 0 {
			verses = append(verses, "")
		}
		current := startBottles - i
		next := current - 1
		verses = append(verses, currentLine(current))
		verses = append(verses, currentLine(current))
		verses = append(verses, "And if one green bottle should accidentally fall,")
		verses = append(verses, nextLine(next))
	}
	return verses
}

func currentLine(n int) string {
	return words[n] + " green bottle" + plural(n) + " hanging on the wall,"
}

func nextLine(n int) string {
	return "There'll be " + strings.ToLower(words[n]) + " green bottle" + plural(n) + " hanging on the wall."
}

func plural(n int) string {
	if n == 1 {
		return ""
	}
	return "s"
}
