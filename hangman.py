#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hangman game with words.txt

@author: tgstern
@author: MITx
"""

import random
import json
import time
import urllib.request
import urllib.error

WORDLIST_FILENAME = "words.txt"

PENDO_DATA_HOST = "https://data.pendo-dev.pendo-dev.com"
PENDO_INTEGRATION_KEY = "36abef66-6008-4623-b711-c64edb62d0f5"


def pendo_track(event_name, properties=None):
    '''
    Sends a Track Event to Pendo via the server-side API.
    '''
    try:
        payload = {
            "type": "track",
            "event": event_name,
            "visitorId": "system",
            "accountId": "system",
            "timestamp": int(time.time() * 1000),
            "properties": properties or {}
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            PENDO_DATA_HOST + "/data/track",
            data=data,
            headers={
                "Content-Type": "application/json",
                "x-pendo-integration-key": PENDO_INTEGRATION_KEY
            },
            method="POST"
        )
        urllib.request.urlopen(req, timeout=5)
    except Exception:
        pass


def loadWords():
    '''
    Returns a list of valid words. Words are strings of lowercase letters.
    '''
    print("Loading word list from file...")
    # inFile: file
    inFile = open(WORDLIST_FILENAME, 'r')
    # line: string
    line = inFile.readline()
    # wordlist: list of strings
    wordlist = line.split()
    print("  ", len(wordlist), "words loaded.")
    return wordlist


def chooseWord(wordlist):
    '''
    wordlist (list): list of words (strings)

    Returns a word from wordlist at random
    '''
    return random.choice(wordlist)


# Load the list of words into the variable wordlist
wordlist = loadWords()


def isWordGuessed(secretWord, lettersGuessed):
    '''
    secretWord: string, the word the user is guessing
    lettersGuessed: list, what letters have been guessed so far
    returns: boolean, True if all the letters of secretWord are in lettersGuessed; False otherwise
    '''
    for c in secretWord:
        if c in lettersGuessed:
            match = True
        else:
            match = False
            break
    return match


def getGuessedWord(secretWord, lettersGuessed):
    '''
    secretWord: string, the word the user is guessing
    lettersGuessed: list, what letters have been guessed so far
    returns: string, comprised of letters and underscores that represents what letters in secretWord have been guessed so far.
    '''
    guess = []
    str1 = ''
    for c in secretWord:
        if c not in lettersGuessed:
            guess.append('_ ')
        else:
            guess.append(c)
    return str1.join(guess)


def getAvailableLetters(lettersGuessed):
    '''
    lettersGuessed: list, what letters have been guessed so far
    returns: string, comprised of letters that represents what letters have not yet been guessed.
    '''
    alphabet = 'abcdefghijklmnopqrstuvwxyz'
    remaining = list(alphabet)
    string = ''
    for c in lettersGuessed:
        remaining.remove(c)
    return string.join(remaining)
    

def hangman(secretWord):
    '''
    secretWord: string, the secret word to guess.

    Starts up an interactive game of Hangman.

    At the start of the game, lets the user know how many letters the secretWord contains.

    After each round, displays to the user the  partially guessed word so far, as well as letters that the user has not yet guessed.

    '''
    print('Welcome to the game, Hangman!')
    print('I am thinking of a word that is ' + str(len(secretWord)) + " letters long.")
    print('-------------')
    pendo_track("game_started", {
        "secret_word_length": len(secretWord),
        "total_guesses_allowed": 8,
        "dictionary_size": len(wordlist)
    })
    lettersGuessed = []
    mistakesMade = 0
    while isWordGuessed(secretWord, lettersGuessed) is False and mistakesMade < 8:
        print(getGuessedWord(secretWord,lettersGuessed))
        print('You have ' + str(8 - mistakesMade) + ' guesses left.')
        print('Available letters: ' + getAvailableLetters(lettersGuessed))
        while True:
            guess = input('Please guess a letter: ')
            if guess.isalpha() and len(guess) == 1:
                break
        if guess in lettersGuessed:
            guess_result = "duplicate"
            print("Oops! You've already guessed that letter.")
        elif guess in secretWord:
            guess_result = "correct"
            lettersGuessed.append(guess.lower())
            print('Good guess!')
        else:
            guess_result = "incorrect"
            lettersGuessed.append(guess.lower())
            print('Sorry! That letter is not in my word.')
            mistakesMade += 1
        correct_count = sum(1 for c in set(secretWord) if c in lettersGuessed)
        unique_letters = len(set(secretWord))
        pendo_track("letter_guessed", {
            "guess_letter": guess.lower(),
            "guess_result": guess_result,
            "guesses_remaining": 8 - mistakesMade,
            "mistakes_made": mistakesMade,
            "letters_guessed_count": len(lettersGuessed),
            "word_progress_pct": round(correct_count / unique_letters * 100)
        })
        print('-------------')
    if mistakesMade == 8:
        print('Too bad, you ran out of guesses. The word was ' + secretWord)
        correct_letters = sum(1 for c in set(secretWord) if c in lettersGuessed)
        unique_in_word = len(set(secretWord))
        pendo_track("game_lost", {
            "secret_word": secretWord,
            "secret_word_length": len(secretWord),
            "unique_letters_guessed": len(lettersGuessed),
            "correct_letters_count": correct_letters,
            "word_progress_pct": round(correct_letters / unique_in_word * 100)
        })
    elif isWordGuessed(secretWord, lettersGuessed) is True:
        print('Congratulations, you won!')
        print('The word was ' + secretWord)
        total_guesses = mistakesMade + len(lettersGuessed)
        pendo_track("game_won", {
            "secret_word": secretWord,
            "secret_word_length": len(secretWord),
            "total_guesses_used": total_guesses,
            "mistakes_made": mistakesMade,
            "unique_letters_guessed": len(lettersGuessed),
            "guesses_remaining": 8 - mistakesMade
        })


# executes the hangman game
secretWord = chooseWord(wordlist).lower()
hangman(secretWord)
