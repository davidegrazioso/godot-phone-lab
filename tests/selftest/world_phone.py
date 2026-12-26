"""Tests of the small 3D world on the simulated phone, used by  python selftest.py --phone"""


def test_touch(phone):
    """Real touches on an object of the 3D world, and on a button inside a viewport of its own."""
    phone.show('world')
    phone.check('the text written in the world is found', phone.find('EXIT') is not None)
    phone.check('what is not there is not found', phone.find('Dragon') is None)
    phone.tap('Coin')
    phone.check('touching the coin takes it', phone.game()['coins'] == 1, phone.game())
    phone.check('the score says so', phone.find('Coins: 1') is not None)
    phone.tap_at(phone.find('Box0')['x'], phone.find('Box0')['y'])
    phone.check('touching a box does not', phone.game()['coins'] == 1, phone.game())
    phone.tap('OpenMap')
    phone.check('touching the button of the map presses it', phone.game()['maps'] == 1, phone.game())
    phone.picture('touched')
