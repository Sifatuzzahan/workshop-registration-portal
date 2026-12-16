from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import RegistrationForm, StatusLookupForm
from .models import Registration, Workshop

WORKSHOPS_PER_PAGE = 3


def workshop_list(request):
    query = request.GET.get("q", "").strip()
    workshops = Workshop.objects.all()
    if query:
        workshops = workshops.filter(Q(title__icontains=query) | Q(code__icontains=query))

    paginator = Paginator(workshops, WORKSHOPS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "workshops/workshop_list.html", {
        "q": query,
        "page_obj": page_obj,
        "paginator": paginator,
    })


def workshop_detail(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)
    return render(request, "workshops/workshop_detail.html", {"workshop": workshop})


def register(request):
    closed_workshop = None
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            registration = form.save()
            return redirect("workshops:registration_success",
                            registration_id=registration.registration_id)
    else:
        initial = {}
        raw = request.GET.get("workshop", "").strip()
        if raw.isascii() and raw.isdigit() and len(raw) < 10:
            workshop = Workshop.objects.filter(pk=int(raw)).first()
            if workshop and workshop.registration_open:
                initial["workshop"] = workshop.pk
            elif workshop:
                closed_workshop = workshop
        form = RegistrationForm(initial=initial)

    has_open_workshops = Workshop.objects.filter(registration_open=True).exists()
    return render(request, "workshops/register.html", {
        "form": form,
        "closed_workshop": closed_workshop,
        "has_open_workshops": has_open_workshops,
    })


def registration_success(request, registration_id):
    registration = get_object_or_404(
        Registration.objects.select_related("workshop"),
        registration_id=registration_id.upper(),
    )
    return render(request, "workshops/registration_success.html", {"registration": registration})


def registration_status(request):
    registration = None
    if request.method == "POST":
        form = StatusLookupForm(request.POST)
        if form.is_valid():
            reference = form.cleaned_data["reference"]
            registration = (
                Registration.objects.select_related("workshop")
                .filter(registration_id=reference)
                .first()
            )
            if registration is None:
                form.add_error(
                    "reference",
                    f"We couldn’t find a registration with ID {reference}. "
                    "Please check the ID and try again.",
                )
    else:
        form = StatusLookupForm()
    return render(request, "workshops/registration_status.html", {
        "form": form,
        "registration": registration,
    })
