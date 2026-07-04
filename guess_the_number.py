import streamlit as st
import random
import math

# --- Page Configuration ---
st.set_page_config(
    page_title="GuessCraft",
    page_icon="🔮",
    layout="centered"
)

# --- Game Initialization ---
def new_game(difficulty):
    """Sets up a new game state based on the chosen difficulty."""
    if difficulty == 'Easy':
        min_range, max_range = 1, 10
        attempts = 4
    elif difficulty == 'Medium':
        min_range, max_range = 1, 100
        attempts = 7
    elif difficulty == 'Hard':
        min_range, max_range = 1, 1000
        attempts = 10
    
    st.session_state.secret_number = random.randint(min_range, max_range)
    st.session_state.min_range = min_range
    st.session_state.max_range = max_range
    st.session_state.max_attempts = attempts
    st.session_state.guesses = []
    st.session_state.game_status = 'playing'
    st.session_state.feedback = f"I've chosen a number between {min_range} and {max_range}. You have {attempts} attempts."

# --- UI & Game Logic ---

# App Header
st.title("🔮 GuessCraft")
st.write("Hello, Hitesh! Welcome to the number guessing challenge. Test your intuition!")

# Get the difficulty from the selectbox *before* initializing the game
# This ensures the very first game uses the correct default difficulty
difficulty_level = st.sidebar.selectbox(
    "Choose your difficulty:",
    options=['Easy', 'Medium', 'Hard'],
    index=1 # Default to Medium
)

# Sidebar for game controls
with st.sidebar:
    st.header("⚙️ Game Settings")

    if st.button("🚀 Start New Game"):
        new_game(difficulty_level)

# Initialize the game if it hasn't started yet
if 'game_status' not in st.session_state:
    new_game(difficulty_level)

# --- Main Game Area ---

# Display game status and feedback
if st.session_state.game_status == 'won':
    st.success(st.session_state.feedback)
    st.balloons()
elif st.session_state.game_status == 'lost':
    st.error(st.session_state.feedback)
else:
    st.info(st.session_state.feedback)

# Display remaining attempts
attempts_left = st.session_state.max_attempts - len(st.session_state.guesses)
st.metric(label="Attempts Remaining", value=f"{attempts_left} / {st.session_state.max_attempts}")

# Input form for the user's guess
if st.session_state.game_status == 'playing':
    with st.form(key="guess_form", clear_on_submit=True):
        user_guess = st.number_input(
            f"Enter your guess ({st.session_state.min_range} - {st.session_state.max_range})",
            min_value=st.session_state.min_range,
            max_value=st.session_state.max_range,
            step=1,
            key="guess_input"
        )
        
        submit_button = st.form_submit_button(label="Submit Guess")

    if submit_button:
        # --- Handle Guess Logic ---
        st.session_state.guesses.append(user_guess)
        attempts_left -= 1

        if user_guess == st.session_state.secret_number:
            st.session_state.game_status = 'won'
            st.session_state.feedback = f"🎉 Outstanding! {st.session_state.secret_number} was the correct number. You guessed it in {len(st.session_state.guesses)} attempts!"
            st.rerun()

        elif attempts_left <= 0:
            st.session_state.game_status = 'lost'
            st.session_state.feedback = f"💥 Game Over! You've used all your attempts. The secret number was {st.session_state.secret_number}."
            st.rerun()

        else:
            direction = "Too High" if user_guess > st.session_state.secret_number else "Too Low"
            
            # Add "hot/cold" feedback
            diff = abs(st.session_state.secret_number - user_guess)
            range_spread = st.session_state.max_range - st.session_state.min_range
            
            closeness = ""
            if diff <= range_spread * 0.1:
                closeness = "🔥 You're getting hot!"
            elif diff >= range_spread * 0.5:
                closeness = "❄️ You're freezing cold."

            st.session_state.feedback = f"{direction}. {closeness}"
            st.rerun()

# Display previous guesses in an expander
if st.session_state.guesses:
    with st.expander("📜 View Guess History"):
        for i, guess in enumerate(reversed(st.session_state.guesses)):
            st.write(f"Attempt #{len(st.session_state.guesses) - i}: **{guess}**")

# Footer
st.markdown("---")
st.markdown("<p style='text-align: center; color: grey;'>Created with precision for your training session.</p>", unsafe_allow_html=True)
