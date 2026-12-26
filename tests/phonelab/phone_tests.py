"""Tests of Star Catch on the simulated phone. Each function called test_... is a test. See docs/phone-tests.md."""
import time


def test_play(phone):
    """A round played with real touches: a touch on a star scores, and at the end there is the result."""
    phone.show('menu')
    phone.tap('PlayButton')
    phone.wait_for('the round starts', lambda game: game['page'] == 'game')
    for turn in range(40):
        star = phone.find('Star*')
        if star:
            # the star keeps falling while the touch travels to the phone: aim lower, once by half a star and once by a whole one,
            # because on a slow computer the touch takes longer
            phone.tap_at(star['x'], star['y'] + star['height'] * (.5, 1)[turn % 2], wait=0)
        if phone.game()['score'] > 0:
            break
    phone.check('touching a star scores', phone.game()['score'] > 0)
    end = phone.wait_for('the round ends', lambda game: game['page'] == 'results', seconds=40)
    phone.check('the best score is kept', end['best'] >= end['score'], end)
    phone.picture('play_result')

    phone.reopen()
    now = phone.game()
    phone.check('after closing and opening the game, the best score is still there', now['best'] == end['best'], (end['best'], now['best']))
    phone.check('it opens on the menu', now['page'] == 'menu', now['page'])


def test_language(phone):
    """The language button changes the texts."""
    phone.show('menu')
    phone.check('it starts in English', phone.find('Play') is not None)
    phone.tap('LanguageButton')
    phone.check('one touch and it is in Italian', phone.find('Gioca') is not None)
