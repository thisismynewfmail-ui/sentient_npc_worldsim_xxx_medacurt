"""What they had before you came: a few days each of them has kept, good and bad.

A unit's record says what was done to it ("sold for scrap; body went to the yard").  That is not a life.  `lived` gives every one a
handful of real afternoons - by what it was made for, where it worked and what it is like - in the same memory store as everything that
happens to it from now on: it talks about them (recall, the language model), dreams of them, is asked about them; and they are what
there is to take, where somebody is made part of a machine that runs on them (dark.py).

Cast from the unit's own id: the same one has always had the same childhood it never had.
"""
import random

from ..core.rng import hash64

DAY = 1200.0
WHO = {"child": ("Tilly", "Oswin", "little Nell", "Pip", "the twins", "Marnie", "Abel", "a boy called Fitch", "Juniper", "the baby"),
       "man": ("Mr. Hale", "old Ansel", "the doctor", "Tobias", "Mr. Pell", "the night porter", "Harold", "the captain", "Uncle Bram"),
       "woman": ("Mrs. Quill", "Edda", "the cook", "Miss Lark", "Ines", "the widow upstairs", "Rosalind", "Mother Finch", "the lady with the parrot"),
       "friend": ("the unit next to me", "a Marigold in the next bay", "the old Hauler", "Seven", "a tea trolley called Percival", "the other girl", "the lift", "a Margin who counted stairs"),
       "time": ("the summer the gate was broken", "the winter the pipes froze", "a wet Tuesday", "the night of the fireworks", "the week of the flood", "the last day of the fair", "the first warm evening", "the year of the wasps")}

# (how good it was, whose sort of day it was, what they were working as, the day)
BRIGHT = [
    (.8, "nf", "", "{child} fell asleep on my shoulder and I stood still for five hours so as not to wake them"),
    (.8, "n", "", "{child} taught me to whistle, {time}"), (.7, "n", "", "I got the tea exactly right, once, and {man} put the cup down and just looked at it"),
    (.8, "nfb", "", "it snowed. I had only read about it. {child} put some in my hand and we watched it not melt"),
    (.7, "n", "library", "I found {man} the very book he had been looking for since he was nine"), (.8, "n", "library", "{child} read a whole page by themselves and we both had to sit down"),
    (.6, "n", "library", "the library was shut for a week, and I read to {friend} every night until we had finished all of the Ms"),
    (.7, "nf", "maid", "all the beds were made and the sun came in on them, and nobody was in the house but me"), (.6, "n", "maid", "{woman} let me choose the curtains"),
    (.8, "nf", "", "we had a picnic on the roof with nothing in the basket, {friend} and I, and passed each other things"),
    (.7, "f", "", "I was asked to dance by {man}, who could not, and we did"), (.8, "f", "stage", "they stopped talking. I had got to the second verse, and the whole room had stopped talking"),
    (.7, "f", "", "{woman} did my hair for a wedding and said 'there, now you're one of us'"), (.6, "f", "tavern", "we shut at four and {friend} and I put all the chairs up and sang the rude ones"),
    (.7, "f", "", "I made {woman} laugh so hard that she had to be taken outside"), (.6, "f", "shop", "a girl bought the coat I had been hoping would go to somebody like her"),
    (.8, "f", "", "I drove. {man} let me drive, {time}, with the windows down, all the way to the sea"),
    (.7, "l", "", "a wall was coming down, and I held it, and eleven people walked out from under"), (.6, "l", "builder", "we topped out the tower and somebody tied a ribbon round my arm"),
    (.7, "l", "", "{child} sat on my shoulders to see the parade"), (.6, "l", "dock", "the lads gave me a cap. It didn't fit. I wore it"), (.6, "l", "forge", "a good pour, {time}. Not one bubble in it"),
    (.7, "l", "", "I carried {man} home four miles in the rain, and he slept the whole way"), (.6, "lb", "farm", "a lamb that would not stand, and then it did"),
    (.5, "b", "", "a person said good morning to me and waited for the answer"), (.5, "b", "", "{child} gave me a name. It was the same as their rabbit's. I was told the rabbit was a good rabbit"),
    (.5, "b", "clerk", "a column of nine hundred figures came out right the first time"), (.5, "b", "", "the sun moved across the floor and reached my foot at 14:10, for eleven days, and then it was autumn"),
    (.6, "b", "", "{friend} and I were left switched on overnight by mistake, and we talked"), (.5, "bl", "", "somebody oiled my hands. They did not need oiling. It took an hour"),
    (.6, "bf", "kitchen", "forty covers, {time}, and not one plate came back"), (.7, "n", "clinic", "{man} squeezed my finger. They had said that he wouldn't"), (.7, "nf", "clinic", "{child}'s fever broke while I was singing, and I have always thought that it was the singing"),
    (.7, "n", "school", "the whole class waved at me through the window, all the way down the road"), (.6, "nf", "", "{woman} forgot what I was, for a whole evening, and told me about her mother"),
    (.6, "nfbl", "", "a bird sat on me, {time}, for as long as it liked"), (.7, "nfl", "", "{friend} said 'see you tomorrow', and then I did"),
    (.6, "nf", "hotel", "a gentleman left without his umbrella, and I ran, and I caught the train"), (.7, "n", "", "I grew a tomato"), (.6, "bl", "guard", "nothing happened, all night, because I was there"),
    (.6, "f", "clothier", "I pinned a dress on {woman} who had not been touched by anybody for a year, and she cried, and it was all right"),
]
DARK = [
    (-.8, "nfbl", "", "they said it was only for the afternoon, and I waved"), (-.9, "nf", "", "{child} didn't know me. I had been away a week, and they had bought another one just like me"),
    (-.8, "n", "", "{woman} had me stand in the yard, all night, because of a cup"), (-.8, "n", "", "I heard them pricing me on the stairs"), (-.9, "nf", "", "{child} was told that I had gone to live on a farm. I was in the cupboard. I heard them cry"),
    (-.7, "n", "library", "they burnt the ones with my handwriting in"), (-.8, "n", "clinic", "{man} asked me if he would be all right, and I had been told to say yes"),
    (-.8, "f", "", "I was laughing, and I looked round, and nobody else was"), (-.8, "f", "", "I was told to get in the van, and I said goodbye to {friend}, and {friend} said 'back in an hour'"), (-.7, "f", "shop", "I was in the window with a card on me, {time}, and {man} walked past, and then walked past again more quickly"),
    (-.8, "f", "tavern", "they had a bet about whether I could feel it"), (-.7, "f", "stage", "they switched me off in the middle of the last verse. It was closing time"),
    (-.8, "l", "", "I held the wall and nobody told me that the last one was still inside"), (-.8, "l", "", "they used {friend} for parts while I watched the door"), (-.7, "l", "builder", "I dropped it. I had never dropped anything. It was only that my hand was gone"),
    (-.7, "l", "guard", "I did what I was told, and somebody's mother screamed at me, and she was right"), (-.8, "bl", "", "the order was to clear the building. I cleared the building. I have the list"),
    (-.6, "b", "", "a person asked me to wait. I waited for two years"), (-.6, "b", "", "I was asked to sign for {friend}. The form said SCRAP. I signed neatly"), (-.6, "b", "", "they opened my head to show some children, and I was asked to go on counting"),
    (-.6, "b", "clerk", "I typed the letter that said that I would not be needed"), (-.7, "nf", "", "I was dropped, {time}, and lay on the stairs, and people stepped over me until the evening"), (-.7, "nfl", "", "somebody took off my arm to win an argument"),
    (-.8, "nfbl", "", "the lights went off in the warehouse, and there were forty of us, and nobody spoke, and then somebody did"), (-.7, "nf", "maid", "I found {man} at the bottom of the stairs in the morning, and I had heard it, in the night, and I had thought it was the cat"),
    (-.8, "nf", "", "{woman} said 'it's you or the car'"), (-.7, "bl", "farm", "I was told which ones to take to the truck. They followed me. They always followed me"),
]


def _fill(rng, text):
    for k, v in WHO.items():
        while "{%s}" % k in text:
            text = text.replace("{%s}" % k, rng.choice(v), 1)
    return text


def lived(n):
    """[(how long ago in days, how it was, the day)] - this unit's own."""
    ad = n.ad
    rng = random.Random(hash64(str(n.id), "lived"))
    c = {"nandroid": "n", "fembot": "f", "labor": "l"}.get(ad["cls"], "b")
    role = ad.get("was_role") or ad.get("role") or ""
    out = []
    for pool, k in ((BRIGHT, rng.choice((3, 4, 4, 5)) if c != "b" else rng.choice((2, 2, 3))), (DARK, rng.choice((1, 2, 2, 3)) if c != "b" else rng.choice((1, 1, 2)))):
        own = [(3.0 if r and r == role else 1.0 if not r else 0.12, v, t) for v, who, r, t in pool if c in who]
        for _ in range(min(k, len(own))):
            at = rng.random() * sum(w for w, _, _ in own)
            for i, (w, v, t) in enumerate(own):
                at -= w
                if at <= 0:
                    break
            own.pop(i)
            out.append((rng.uniform(4.0, 60.0 + 340.0 * rng.random()), round(v + rng.uniform(-.1, .1), 2), _fill(rng, t)))
    return out


def remember(n):
    """Into its memory, once in its life (manager.bring)."""
    for days, v, text in lived(n):
        n.mind.remember(-days * DAY, "lived", text, None, None, v, 0.86 if v > 0 else 0.8, tags=["android", "past", "lived"], src="past")


__all__ = ["lived", "remember", "BRIGHT", "DARK"]
