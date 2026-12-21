package bowling

import "errors"

// Game keeps track of the rolls of a single ten-pin bowling game.
type Game struct {
	rolls []int
}

// maxRolls is the maximum number of throws in a complete game.
const maxRolls = 21

// Errors returned by Roll and Score.
var (
	ErrInvalidPins  = errors.New("invalid number of pins")
	ErrInvalidRoll  = errors.New("roll is not allowed in the current frame")
	ErrTooManyRolls = errors.New("the game is already over")
	ErrGameNotOver  = errors.New("the game is not over yet")
)

// NewGame returns a new game with no rolls recorded.
func NewGame() *Game {
	return &Game{}
}

// Roll records the number of pins knocked down by a single throw.
func (g *Game) Roll(pins int) error {
	if pins < 0 || pins > 10 {
		return ErrInvalidPins
	}
	if len(g.rolls) >= maxRolls {
		return ErrTooManyRolls
	}
	if err := g.validate(len(g.rolls), pins); err != nil {
		return err
	}

	g.rolls = append(g.rolls, pins)
	return nil
}

// validate reports whether the pins knocked down on the throw at index n is legal.
func (g *Game) validate(n, pins int) error {
	if n >= 18 {
		return g.validateTenthFrame(n, pins)
	}

	// Second throw of a frame: a strike ends the frame, and the two throws
	// together can never knock down more than ten pins.
	if n%2 == 1 {
		if prev := g.rolls[n-1]; prev == 10 || prev+pins > 10 {
			return ErrInvalidRoll
		}
	}

	return nil
}

// validateTenthFrame validates the one or two fill balls of the tenth frame.
func (g *Game) validateTenthFrame(n, pins int) error {
	first := g.rolls[18]

	switch n {
	case 18:
		return nil
	case 19:
		// A fill ball is only thrown after a strike or a spare.
		if first == 10 || first+pins == 10 {
			return nil
		}
		return ErrInvalidRoll
	default:
		if first == 10 || first+g.rolls[19] == 10 {
			return nil
		}
		return ErrInvalidRoll
	}
}

// Score returns the total score of the game.
func (g *Game) Score() (int, error) {
	if !g.isComplete() {
		return 0, ErrGameNotOver
	}

	total := 0
	i := 0
	for frame := 0; frame < 10; frame++ {
		switch {
		case g.rolls[i] == 10: // strike: ten plus the next two throws
			total += 10 + g.rolls[i+1] + g.rolls[i+2]
			i++
		case g.rolls[i]+g.rolls[i+1] == 10: // spare: ten plus the next throw
			total += 10 + g.rolls[i+2]
			i += 2
		default: // open frame: the pins knocked down
			total += g.rolls[i] + g.rolls[i+1]
			i += 2
		}
	}

	return total, nil
}

// isComplete reports whether enough throws have been recorded to score the game.
func (g *Game) isComplete() bool {
	if len(g.rolls) < 18 {
		return false
	}
	if len(g.rolls) == maxRolls {
		return true
	}

	// An open tenth frame needs no fill ball.
	return len(g.rolls) == 20 && g.rolls[18]+g.rolls[19] < 10
}
