document.addEventListener('DOMContentLoaded', function() {
    // Get all submit buttons
    const submitButtons = document.querySelectorAll('.submit-identify');

    submitButtons.forEach(button => {
        button.addEventListener('click', function() {
            const card = this.closest('.identify-card');
            const questionId = card.getAttribute('data-question-id');
            const selectedOption = card.querySelector(`input[name="option-${questionId}"]:checked`);

            // Check if an option is selected
            if (!selectedOption) {
                alert('Please select an answer first!');
                return;
            }

            const userAnswer = selectedOption.value;
            const isRealUserAnswer = userAnswer === 'real';

            // Disable the button and options
            button.disabled = true;
            card.querySelectorAll(`input[name="option-${questionId}"]`).forEach(input => {
                input.disabled = true;
            });

            // Send AJAX request to submit answer
            fetch('/identify-game/submit', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCSRFToken()
                },
                body: JSON.stringify({
                    question_id: questionId,
                    user_answer: isRealUserAnswer
                })
            })
            .then(response => response.json())
            .then(data => {
                const resultElement = card.querySelector('.result');
                const reasonElement = card.querySelector('.reason');
                const knowledgeLinkElement = card.querySelector('.knowledge-link');

                // Show result
                resultElement.classList.remove('hidden');
                if (data.is_correct) {
                    resultElement.textContent = 'Correct! 🎉';
                    resultElement.classList.add('correct');
                    selectedOption.closest('label').classList.add('bg-green-100', 'border-green-500');
                } else {
                    resultElement.textContent = `Incorrect! This is ${data.is_real ? 'real jade' : 'a fake'}.`;
                    resultElement.classList.add('incorrect');
                    selectedOption.closest('label').classList.add('bg-red-100', 'border-red-500');
                    // Highlight correct answer
                    const correctValue = data.is_real ? 'real' : 'fake';
                    const correctOption = card.querySelector(`input[name="option-${questionId}"][value="${correctValue}"]`);
                    if (correctOption) {
                        correctOption.closest('label').classList.add('bg-green-100', 'border-green-500');
                    }
                }

                // Show reason
                reasonElement.classList.remove('hidden');
                reasonElement.textContent = data.reason;

                // Show knowledge link if available
                if (data.knowledge_link) {
                    knowledgeLinkElement.classList.remove('hidden');
                    knowledgeLinkElement.querySelector('a').setAttribute('href', data.knowledge_link);
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('An error occurred while submitting your answer. Please try again.');
                button.disabled = false;
                card.querySelectorAll(`input[name="option-${questionId}"]`).forEach(input => {
                    input.disabled = false;
                });
            });
        });
    });

    // Helper function to get CSRF token
    function getCSRFToken() {
        const cookies = document.cookie.split(';');
        for (let cookie of cookies) {
            const [name, value] = cookie.trim().split('=');
            if (name === 'csrf_token') {
                return value;
            }
        }
        return '';
    }
});