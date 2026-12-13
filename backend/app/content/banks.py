"""Curated content banks for Unspoken games."""

WOULD_YOU_RATHER_BANK = [
    {"id": "wyr1", "category": "Funny", "option_a": "Always speak your mind", "option_b": "Never speak again"},
    {"id": "wyr2", "category": "Lifestyle", "option_a": "Live without music", "option_b": "Live without movies"},
    {"id": "wyr3", "category": "Adventure", "option_a": "Explore the deep ocean", "option_b": "Explore outer space"},
    {"id": "wyr4", "category": "Hypothetical", "option_a": "Have a rewind button", "option_b": "Have a pause button"},
    {"id": "wyr5", "category": "Difficult Choices", "option_a": "Always be 10 minutes late", "option_b": "Always be 30 minutes early"},
    {"id": "wyr6", "category": "Friendship", "option_a": "Take a road trip with friends", "option_b": "Relax at a quiet cabin"},
    {"id": "wyr7", "category": "Funny", "option_a": "Talk like a pirate for a week", "option_b": "Walk backwards for a day"},
    {"id": "wyr8", "category": "Deep", "option_a": "Know how every story ends", "option_b": "Be surprised every time"},
    {"id": "wyr9", "category": "Adventure", "option_a": "Speak every language fluently", "option_b": "Play every instrument well"},
    {"id": "wyr10", "category": "Lifestyle", "option_a": "Free coffee forever", "option_b": "Free flights forever"},
]

HOW_WELL_BANK = [
    {"id": "hw1", "category": "Food", "text": "What is my go-to comfort food?"},
    {"id": "hw2", "category": "Habits", "text": "What time do I usually wake up on weekends?"},
    {"id": "hw3", "category": "Preferences", "text": "What is a movie I can rewatch anytime?"},
    {"id": "hw4", "category": "Personality", "text": "What is my biggest pet peeve?"},
    {"id": "hw5", "category": "Dreams", "text": "What country is at the top of my travel wish list?"},
    {"id": "hw6", "category": "Memories", "text": "What was my favourite subject in school?"},
    {"id": "hw7", "category": "Friendship", "text": "How do I prefer to celebrate my birthday?"},
    {"id": "hw8", "category": "Food", "text": "What is a food I simply cannot stand?"},
    {"id": "hw9", "category": "Preferences", "text": "Do I prefer texting, calling, or voice notes?"},
    {"id": "hw10", "category": "Personality", "text": "What cheers me up fastest after a long day?"},
]

EMOJI_DETECTIVE_BANK = [
    {"prompt": "🦁 👑", "hint": "Animated Disney movie", "answer": "The Lion King", "accepted": ["the lion king", "lion king"]},
    {"prompt": "🕷️ 🧑", "hint": "Marvel superhero", "answer": "Spider-Man", "accepted": ["spider-man", "spiderman", "spider man"]},
    {"prompt": "☕ 🏠", "hint": "A place to work or relax", "answer": "Coffee House", "accepted": ["coffee house", "cafe", "coffee shop"]},
    {"prompt": "🚢 🧊", "hint": "1997 film", "answer": "Titanic", "accepted": ["titanic"]},
    {"prompt": "🍎 📱", "hint": "Tech device", "answer": "iPhone", "accepted": ["iphone", "apple phone"]},
    {"prompt": "🌧️ 🌈", "hint": "Appears after a storm", "answer": "Rainbow", "accepted": ["rainbow"]},
    {"prompt": "🔥 🦊", "hint": "Web browser or animal", "answer": "Firefox", "accepted": ["firefox", "fire fox"]},
    {"prompt": "🌙 🚶", "hint": "Dance move or space event", "answer": "Moonwalk", "accepted": ["moonwalk", "moon walk"]},
    {"prompt": "🌻 🛢️", "hint": "Cooking ingredient", "answer": "Sunflower Oil", "accepted": ["sunflower oil"]},
    {"prompt": "⏰ 🐝", "hint": "Never mind, think of 'Bee' + 'Time' -> Honeybee?", "answer": "Time Flies", "accepted": ["time flies"]},
]

BRAIN_SPRINT_BANK = [
    {"prompt": "What has keys but can't open locks?", "hint": "Musical instrument", "answer": "Piano", "accepted": ["piano", "a piano"]},
    {"prompt": "What comes next: 2, 4, 8, 16, ...?", "hint": "Multiply by 2", "answer": "32", "accepted": ["32"]},
    {"prompt": "What gets wetter the more it dries?", "hint": "Used after a shower", "answer": "Towel", "accepted": ["towel", "a towel"]},
    {"prompt": "If you have 3 apples and take away 2, how many do you have?", "hint": "Read carefully: you took 2", "answer": "2", "accepted": ["2", "two"]},
    {"prompt": "What has hands but cannot clap?", "hint": "Tells time", "answer": "Clock", "accepted": ["clock", "a clock"]},
    {"prompt": "What is 15% of 200?", "hint": "10% is 20, 5% is 10", "answer": "30", "accepted": ["30"]},
    {"prompt": "Which month has 28 days?", "hint": "Trick question — all of them!", "answer": "All of them", "accepted": ["all of them", "all", "every month", "february"]},
    {"prompt": "What word is spelled incorrectly in every dictionary?", "hint": "Look at the word itself", "answer": "Incorrectly", "accepted": ["incorrectly"]},
    {"prompt": "What comes next: 1, 1, 2, 3, 5, 8, ...?", "hint": "Fibonacci sequence", "answer": "13", "accepted": ["13"]},
    {"prompt": "What has one eye but cannot see?", "hint": "Used for sewing", "answer": "Needle", "accepted": ["needle", "a needle"]},
]

WORD_SCRAMBLE_BANK = [
    {"prompt": "Unscramble: L P A E P", "hint": "A common fruit", "answer": "Apple", "accepted": ["apple"]},
    {"prompt": "Unscramble: R F I E N D", "hint": "Someone close to you", "answer": "Friend", "accepted": ["friend"]},
    {"prompt": "Unscramble: N O M U A T I N", "hint": "Tall natural landform", "answer": "Mountain", "accepted": ["mountain"]},
    {"prompt": "Unscramble: S C M U I", "hint": "Songs and melodies", "answer": "Music", "accepted": ["music"]},
    {"prompt": "Unscramble: R E V I R", "hint": "Flowing water", "answer": "River", "accepted": ["river"]},
    {"prompt": "Unscramble: C E B A H", "hint": "Sand and waves", "answer": "Beach", "accepted": ["beach"]},
    {"prompt": "Unscramble: T S O R Y", "hint": "A tale told aloud", "answer": "Story", "accepted": ["story"]},
    {"prompt": "Unscramble: G H A U L", "hint": "What you do at a good joke", "answer": "Laugh", "accepted": ["laugh"]},
    {"prompt": "Unscramble: D R A E M", "hint": "Goal or sleep vision", "answer": "Dream", "accepted": ["dream"]},
    {"prompt": "Unscramble: P A C M S O S", "hint": "Points North", "answer": "Compass", "accepted": ["compass"]},
]

WHAT_WOULD_WE_DO_BANK = [
    {"prompt": "You find a locked suitcase on a deserted beach. What do you do?"},
    {"prompt": "Your group's flight is delayed 8 hours at midnight. How do you spend it?"},
    {"prompt": "You win a free all-expenses-paid weekend anywhere for the group. Where do you go?"},
    {"prompt": "The power goes out across the whole neighbourhood on a Friday night. What's the plan?"},
    {"prompt": "You accidentally get invited to a celebrity's private dinner. How do you blend in?"},
    {"prompt": "Your car runs out of fuel 5km from a cozy village at sunset. Who leads the walk?"},
    {"prompt": "You discover a secret door behind your favourite cafe's bookshelf. Do you open it?"},
    {"prompt": "Someone hands your group a mysterious map with no legend. What's step one?"},
    {"prompt": "You have 24 hours with zero internet or phones as a group. What do you do first?"},
    {"prompt": "Your group has to cook a 3-course meal together in 45 minutes. Who does what?"},
]
