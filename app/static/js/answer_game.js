document.addEventListener('DOMContentLoaded', function() {
    // 提前获取登录状态
    const isAuthenticated = document.getElementById('is-authenticated')?.value === 'true';

    // 获取所有提交按钮
    const submitButtons = document.querySelectorAll('.submit-answer');
    if (!submitButtons.length) return;

    submitButtons.forEach(button => {
        button.addEventListener('click', async function() {
            // 防止重复提交
            if (this.disabled) return;

            // 未登录状态拦截
            if (!isAuthenticated) {
                if (confirm('Please log in to submit answers. Redirect to login page?')) {
                    const currentUrl = encodeURIComponent(window.location.href);
                    window.location.href = `/auth/login?next=${currentUrl}`;
                }
                return;
            }

            // 获取父容器和问题ID
            const card = this.closest('.question-card');
            if (!card) {
                console.error('Question card container not found');
                alert('An error occurred: invalid question structure');
                return;
            }

            const questionId = card.dataset.questionId;
            if (!questionId || isNaN(questionId)) {
                console.error('Invalid question ID:', questionId);
                alert('An error occurred: invalid question ID');
                return;
            }

            // 获取选中的答案
            const selectedOption = card.querySelector(`input[name="option-${questionId}"]:checked`);
            if (!selectedOption) {
                alert('Please select an answer first!');
                return;
            }
            const userAnswer = selectedOption.value;

            // 禁用交互元素，防止重复提交
            this.disabled = true;
            this.textContent = 'Submitting...';
            const allOptions = card.querySelectorAll(`input[name="option-${questionId}"]`);
            allOptions.forEach(input => input.disabled = true);

            try {
                // 发送请求（不带CSRF令牌，需后端已禁用CSRF保护）
                const response = await Promise.race([
                    fetch('/answer-game/submit', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'  // 移除CSRF令牌头
                        },
                        body: JSON.stringify({
                            question_id: Number(questionId),
                            user_answer: userAnswer
                        })
                    }),
                    new Promise((_, reject) =>
                        setTimeout(() => reject(new Error('Request timed out. Please try again.')), 10000)
                    )
                ]);

                // 处理HTTP错误状态码
                if (!response.ok) {
                    const errorData = await response.json().catch(() => null);
                    const errorMsg = errorData?.message || `Server error (${response.status})`;
                    throw new Error(errorMsg);
                }

                // 解析响应数据
                const data = await response.json();
                if (!data) {
                    throw new Error('Empty response from server');
                }

                // 显示结果
                const resultElement = card.querySelector('.result');
                const analysisElement = card.querySelector('.analysis');
                if (!resultElement) {
                    throw new Error('Result display element not found');
                }

                // 重置样式
                resultElement.className = 'result mt-4 font-semibold';
                allOptions.forEach(input => {
                    const label = input.closest('label');
                    if (label) label.className = 'block p-3 border rounded';
                });

                // 显示结果
                resultElement.classList.remove('hidden');
                if (data.is_correct) {
                    resultElement.textContent = 'Correct! 🎉';
                    resultElement.classList.add('text-green-600');
                    selectedOption.closest('label')?.classList.add('bg-green-50', 'border-green-500');
                } else {
                    resultElement.textContent = `Incorrect! The correct answer is ${data.correct_answer || 'unknown'}`;
                    resultElement.classList.add('text-red-600');
                    selectedOption.closest('label')?.classList.add('bg-red-50', 'border-red-500');

                    // 高亮正确答案
                    if (data.correct_answer) {
                        const correctOption = card.querySelector(`input[name="option-${questionId}"][value="${data.correct_answer}"]`);
                        correctOption?.closest('label')?.classList.add('bg-green-50', 'border-green-500');
                    }
                }

                // 显示解析
                if (analysisElement && data.analysis) {
                    analysisElement.classList.remove('hidden');
                    analysisElement.textContent = data.analysis;
                } else if (analysisElement) {
                    analysisElement.classList.add('hidden');
                }

            } catch (error) {
                // 错误处理
                console.error('Submission error:', error);
                alert(`Failed to submit answer: ${error.message}`);

                // 恢复按钮和选项状态
                this.disabled = false;
                this.textContent = 'Submit Answer';
                allOptions.forEach(input => input.disabled = false);
            }
        });
    });

});