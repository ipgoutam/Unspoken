from app.content.banks import (
    BRAIN_SPRINT_BANK,
    EMOJI_DETECTIVE_BANK,
    HOW_WELL_BANK,
    WHAT_WOULD_WE_DO_BANK,
    WORD_SCRAMBLE_BANK,
    WOULD_YOU_RATHER_BANK,
)
from app.game_engine.base import BaseGameEngine
from app.game_engine.games.game_01_20_questions.engine import TwentyQuestionsEngine
from app.game_engine.games.game_02_this_or_that.engine import ThisOrThatEngine
from app.game_engine.games.game_07_memory_match.engine import MemoryMatchEngine
from app.game_engine.games.game_10_draw_and_guess.engine import ACT_PROMPTS, DRAW_WORDS, PerformerGuessEngine
from app.game_engine.games.game_11_who_am_i.engine import WhoAmIEngine
from app.game_engine.games.game_13_caption_battle.engine import CaptionBattleEngine
from app.game_engine.games.game_18_timeline_challenge.engine import TimelineChallengeEngine
from app.game_engine.games.game_19_spot_the_difference.engine import SpotTheDifferenceEngine
from app.game_engine.games.game_20_secret_facts.engine import SecretFactsEngine
from app.game_engine.games.game_21_reaction_race.engine import ReactionRaceEngine
from app.game_engine.games.game_22_rock_paper_scissors.engine import RPSTournamentEngine
from app.game_engine.games.game_29_uno.engine import UnoEngine
from app.game_engine.games.game_30_ludo.engine import LudoEngine
from app.game_engine.patterns.rotating_prompt import RotatingPromptEngine
from app.game_engine.patterns.simultaneous_choice import SimultaneousChoiceEngine
from app.game_engine.patterns.prediction_voting import PredictionVotingEngine
from app.game_engine.patterns.speed_puzzle import SpeedPuzzleEngine

_ENGINES: dict[str, BaseGameEngine] = {
    "20-questions": TwentyQuestionsEngine(),
    "this-or-that": ThisOrThatEngine(),
    "how-well-do-you-know-me": PredictionVotingEngine("how-well-do-you-know-me", HOW_WELL_BANK),
    "two-truths-one-lie": PredictionVotingEngine("two-truths-one-lie", [
        {"text": "Share two truths and one lie. Others will guess the lie!"},
    ], max_rounds=5),
    "would-you-rather": SimultaneousChoiceEngine("would-you-rather", WOULD_YOU_RATHER_BANK),
    "emoji-detective": SpeedPuzzleEngine("emoji-detective", EMOJI_DETECTIVE_BANK),
    "memory-match": MemoryMatchEngine(),
    "spin-the-wheel": RotatingPromptEngine("spin-the-wheel", [
        {"text": "Do your best impression of another player."},
        {"text": "Share a funny childhood story in 30 seconds."},
        {"text": "Give everyone in the room a genuine compliment."},
        {"text": "Hum a song and let others guess it."},
    ], max_rounds=15),
    "mind-reader": PredictionVotingEngine("mind-reader", [
        {"text": "If you won a free weekend trip tomorrow, where would you go?"},
        {"text": "What is the first thing you notice when you meet someone new?"},
        {"text": "What is your ideal rainy-day activity?"},
    ]),
    "draw-and-guess": PerformerGuessEngine("draw-and-guess", DRAW_WORDS),
    "who-am-i": WhoAmIEngine(),
    "predict-me": SimultaneousChoiceEngine("predict-me", [
        {"prompt": "Which option will get the most votes in the group: Morning Coffee or Evening Tea?"},
        {"prompt": "How many players in this room have travelled outside the country?"},
    ]),
    "caption-battle": CaptionBattleEngine(),
    "story-builder": RotatingPromptEngine("story-builder", [
        {"text": "It was a quiet Tuesday evening until the doorbell rang twice..."},
        {"text": "The old map in the attic had one circled island..."},
    ], max_rounds=20),
    "word-association": RotatingPromptEngine("word-association", [
        {"text": "Starting word: OCEAN"},
        {"text": "Continue the chain!"},
        {"text": "Continue the chain!"},
        {"text": "Continue the chain!"},
        {"text": "Continue the chain!"},
    ], max_rounds=10, no_repeat_words=True),
    "act-it-out": PerformerGuessEngine("act-it-out", ACT_PROMPTS),
    "remember-when": PredictionVotingEngine("remember-when", [
        {"text": "What was the funniest moment from our last group outing?"},
        {"text": "Who was the last person to arrive at our last meetup?"},
    ]),
    "timeline-challenge": TimelineChallengeEngine(),
    "spot-the-difference": SpotTheDifferenceEngine(),
    "secret-facts": SecretFactsEngine(),
    "reaction-race": ReactionRaceEngine(),
    "rock-paper-scissors": RPSTournamentEngine(),
    "brain-sprint": SpeedPuzzleEngine("brain-sprint", BRAIN_SPRINT_BANK),
    "word-scramble": SpeedPuzzleEngine("word-scramble", WORD_SCRAMBLE_BANK),
    "what-would-we-do": SimultaneousChoiceEngine("what-would-we-do", WHAT_WOULD_WE_DO_BANK),
    "escape-together": SpeedPuzzleEngine("escape-together", [
        {"prompt": "The cabin door has a 3-digit lock: 'Count the corners of a triangle, a square, and a circle.'", "hint": "3, 4, 0", "answer": "340", "accepted": ["340"]},
    ], cooperative=True),
    "mystery-detective": SpeedPuzzleEngine("mystery-detective", [
        {"prompt": "Clue: The library clock stopped at 9:15. Only the butler had no alibi between 9:00 and 9:30. Who is the suspect?", "hint": "Check the alibi", "answer": "Butler", "accepted": ["butler", "the butler"]},
    ], cooperative=True),
    "treasure-hunt": SpeedPuzzleEngine("treasure-hunt", [
        {"prompt": "Riddle: I have cities, but no houses; mountains, but no trees; and water, but no fish. What am I?", "hint": "Used for navigation", "answer": "Map", "accepted": ["map", "a map"]},
    ], cooperative=True),
    "uno": UnoEngine(),
    "ludo": LudoEngine(),
}


def get_game_engine(game_id: str) -> BaseGameEngine | None:
    return _ENGINES.get(game_id)


def list_registered_game_ids() -> list[str]:
    return list(_ENGINES.keys())
