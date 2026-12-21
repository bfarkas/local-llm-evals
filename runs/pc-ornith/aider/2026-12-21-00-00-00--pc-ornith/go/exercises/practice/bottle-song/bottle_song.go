package bottlesong

import "strings"

func Recite(startBottles, takeDown int) []string {
	var lines []string
	for i := 0; i < takeDown; i++ {
		n := startBottles - i
		lines = append(lines, verse(n)...)
		if i < takeDown-1 {
			lines = append(lines, "")
		}
	}
	return lines
}

func numberName(n int) string {
	switch n {
	case 0:
		return "no"
	case 1:
		return "one"
	case 2:
		return "two"
	case 3:
		return "three"
	case 4:
		return "four"
	case 5:
		return "five"
	case 6:
		return "six"
	case 7:
		return "seven"
	case 8:
		return "eight"
	case 9:
		return "nine"
	case 10:
		return "ten"
	default:
		return ""
	}
}

func bottleWord(n int) string {
	if n == 1 {
		return "bottle"
	}
	return "bottles"
}

func verse(n int) []string {
	num := numberName(n)
	bottle := bottleWord(n)
	capNum := strings.ToUpper(num[:1]) + num[1:]

	firstLine := capNum + " green " + bottle + " hanging on the wall,"
	line3 := "And if one green bottle should accidentally fall,"
	lastLine := "There'll be " + numberName(n-1) + " green " + bottleWord(n-1) + " hanging on the wall."

	return []string{firstLine, firstLine, line3, lastLine}
}
