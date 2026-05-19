import random

from django.shortcuts import redirect, render


class Cat:
    IMAGE_HAPPY = 'cat_app/images/cat_happy.jpg'
    IMAGE_NEUTRAL = 'cat_app/images/cat_neutral.jpg'
    IMAGE_SAD = 'cat_app/images/cat_sad.jpg'
    MIN_VALUE = 0
    MAX_VALUE = 100

    def __init__(self, name, age=1, satiety=40, happiness=40, sleeping=False):
        self.name = name
        self.age = age
        self.satiety = satiety
        self.happiness = happiness
        self.sleeping = sleeping
        self.message = ''

    @classmethod
    def from_session(cls, data):
        return cls(
            name=data.get('name', ''),
            age=data.get('age', 1),
            satiety=data.get('satiety', 40),
            happiness=data.get('happiness', 40),
            sleeping=data.get('sleeping', False),
        )

    def to_session(self):
        return {
            'name': self.name,
            'age': self.age,
            'satiety': self.satiety,
            'happiness': self.happiness,
            'sleeping': self.sleeping,
        }

    def clamp(self):
        self.satiety = max(self.MIN_VALUE, min(self.satiety, self.MAX_VALUE))
        self.happiness = max(self.MIN_VALUE, min(self.happiness, self.MAX_VALUE))

    def avatar(self):
        if self.happiness >= 70:
            return self.IMAGE_HAPPY
        if self.happiness >= 30:
            return self.IMAGE_NEUTRAL
        return self.IMAGE_SAD

    def feed(self):
        if self.sleeping:
            self.message = 'Кота нельзя кормить, пока он спит.'
            return

        self.satiety += 15
        self.happiness += 5
        self.message = 'Кот поел и стал более довольным.'

        if self.satiety > 100:
            self.happiness -= 30
            self.message = 'Кот перекормлен и немного расстроен.'

        self.clamp()

    def play(self):
        if self.sleeping:
            self.sleeping = False
            self.happiness -= 5
            self.message = 'Кот проснулся, но игра нарушила его сон.'
            self.clamp()
            return

        if random.randint(1, 3) == 1:
            self.happiness = 0
            self.message = 'Кот пришёл в ярость во время игры.'
        else:
            self.happiness += 15
            self.satiety -= 10
            self.message = 'Кот поиграл и стал счастливее.'

        self.clamp()

    def sleep(self):
        if self.sleeping:
            self.message = 'Кот уже спит и отдыхает.'
            return

        self.sleeping = True
        self.message = 'Кот улёгся спать и набирается сил.'


def get_cat_from_session(session):
    data = session.get('cat')
    if not data:
        return None
    return Cat.from_session(data)


def home(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if not name:
            return render(request, 'cat_app/index.html', {'error': 'Введите имя кота.'})

        cat = Cat(name=name)
        request.session['cat'] = cat.to_session()
        return redirect('cat_app:cat_info')

    return render(request, 'cat_app/index.html')


def cat_info(request):
    cat = get_cat_from_session(request.session)
    if not cat:
        return redirect('cat_app:home')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'feed':
            cat.feed()
        elif action == 'play':
            cat.play()
        elif action == 'sleep':
            cat.sleep()
        else:
            cat.message = 'Неверное действие.'

        request.session['cat'] = cat.to_session()

    context = {
        'cat': cat,
        'avatar_url': cat.avatar(),
    }
    return render(request, 'cat_app/cat_info.html', context)
