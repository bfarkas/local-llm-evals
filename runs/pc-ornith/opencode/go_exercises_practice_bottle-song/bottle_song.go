package bottlesong

import "strings"

func Recite(startBottles, takeDown int) []string {
	words := []string{"Ten", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"}

	lines := make([]string, 0, takeDown*4)

	for i := 0; i < takeDown; i++ {
		current := startBottles - i
		next := current - 1

		line := func(count int) string {
			if count == 0 {
				return "No"
			}
			if count < 0 || count > 10 {
				return "No"
			}
			return words[count]
		}

		plural := func(count int) string {
			if count == 1 {
				return "bottle"
			}
			return "bottles"
		}

		verse := []string{
			line(current) + " green " + plural(current) + " hanging on the wall,",
			line(current) + " green " + plural(current) + " hanging on the wall,",
			"And if one green bottle should accidentally fall,",
			"There'll be " + strings.ToLower(line(next)) + " green " + plural(next) + " hanging on the wall.",
		}

		lines = append(lines, verse...)

		if i < takeDown-1 {
			lines = append(lines, "")
		}
	}

	return lines
}
