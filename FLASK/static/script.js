// Ждем, пока загрузится страница
document.addEventListener('DOMContentLoaded', () => {
    const courseList = document.getElementById('courseList');

    // 1. Проверяем, есть ли данные из config.js
    if (typeof COURSE_DATA === 'undefined' || COURSE_DATA.length === 0) {
        courseList.innerHTML = '<p style="text-align:center; color:#94a3b8;">Уроки пока не добавлены. Зайдите в админку и создайте config.js</p>';
        return;
    }

    // 2. Функция отрисовки уроков на странице
    courseList.innerHTML = COURSE_DATA.map((lesson, index) => `
        <div class="lesson-card" data-search="${lesson.title.toLowerCase()} ${lesson.description.toLowerCase()}">
            <div class="lesson-header" onclick="toggleLesson(this)">
                <div class="lesson-info">
                    <span class="lesson-index">${String(index + 1).padStart(2, '0')}</span>
                    <div>
                        <h3>${lesson.title}</h3>
                        <span class="duration">${lesson.duration}</span>
                    </div>
                </div>
            </div>
            <div class="lesson-body">
                <div class="video-container">
                    <div class="description-box">
                        <p>${lesson.description}</p>
                        
                        ${lesson.timecodes && lesson.timecodes.length > 0 ? `
                        <div class="timecodes">
                            <span class="timecodes-title">Перейти к моменту:</span>
                            ${lesson.timecodes.map(tc => `
                                <button class="timecode-btn" data-time="${tc.time}">${tc.label}</button>
                            `).join('')}
                        </div>
                        ` : ''}

                    </div>
                    <div class="video-player">
                        <video controls preload="metadata">
                            <source src="${lesson.videoPath}" type="video/mp4">
                            Ваш браузер не поддерживает видео.
                        </video>
                    </div>
                </div>
            </div>
        </div>
    `).join('');

    // 3. Логика Умного поиска
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const val = this.value.toLowerCase();
            document.querySelectorAll('.lesson-card').forEach(card => {
                if (card.dataset.search.includes(val)) {
                    card.style.display = 'block';
                } else {
                    card.style.display = 'none';
                    // Закрываем карточку, если она скрыта поиском
                    const body = card.querySelector('.lesson-body');
                    body.style.maxHeight = null;
                    const video = body.querySelector('video');
                    if(video) video.pause();
                }
            });
        });
    }
});

// 4. Логика открытия/закрытия аккордеона (вынесена глобально)
function toggleLesson(header) {
    const card = header.parentElement;
    const body = card.querySelector('.lesson-body');
    const allCards = document.querySelectorAll('.lesson-card');

    // Закрываем другие карточки и ставим их видео на паузу
    allCards.forEach(c => {
        if (c !== card) {
            c.querySelector('.lesson-body').style.maxHeight = null;
            const video = c.querySelector('video');
            if (video) video.pause();
        }
    });

    // Открываем текущую
    if (body.style.maxHeight) {
        body.style.maxHeight = null;
        const video = body.querySelector('video');
        if (video) video.pause(); // Пауза при закрытии
    } else {
        body.style.maxHeight = body.scrollHeight + "px";
    }
}

// 5. Логика кликов по таймкодам
document.addEventListener('click', (e) => {
    if (e.target.classList.contains('timecode-btn')) {
        const time = parseInt(e.target.dataset.time);
        const video = e.target.closest('.lesson-body').querySelector('video');
        if (video) {
            video.currentTime = time;
            video.play();
        }
    }
});