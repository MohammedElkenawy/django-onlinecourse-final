from django.shortcuts import get_object_or_404, render
from django.http import HttpResponseRedirect
from django.urls import reverse
from .models import Course, Enrollment, Question, Choice, Submission


def extract_answers(request):
    submitted_answers = []
    for key in request.POST:
        if key.startswith('choice'):
            value = request.POST.getlist(key)
            for v in value:
                submitted_answers.append(int(v))
    return submitted_answers


def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    user = request.user
    enrollment, _ = Enrollment.objects.get_or_create(user=user, course=course)
    submission = Submission.objects.create(enrollment=enrollment)
    choice_ids = extract_answers(request)
    submission.choices.set(choice_ids)
    submission.save()
    return HttpResponseRedirect(
        reverse('onlinecourse:show_exam_result', args=(course.id, submission.id))
    )


def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)
    selected_ids = list(submission.choices.values_list('id', flat=True))

    total_score = 0
    possible_score = 0
    results = []

    for question in course.question_set.all():
        possible_score += question.grade
        passed = question.is_get_score(selected_ids)
        if passed:
            total_score += question.grade
        results.append({
            'question': question,
            'passed': passed,
        })

    grade_percent = int((total_score / possible_score) * 100) if possible_score else 0
    context = {
        'course': course,
        'submission': submission,
        'selected_ids': selected_ids,
        'grade': grade_percent,
        'total_score': total_score,
        'possible_score': possible_score,
        'results': results,
    }
    return render(request, 'onlinecourse/exam_result_bootstrap.html', context)
