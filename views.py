from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import RegistrationForm, StatusLookupForm
from .models import Registration, Workshop


def catalog_view(request):
    query = request.GET.get("q", "").strip()
    workshops = Workshop.objects.all()

    if query:
        workshops = workshops.filter(
            Q(title__icontains=query) | Q(workshop_code__icontains=query)
        )

    paginator = Paginator(workshops, 3)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(
        request,
        "workshops/catalog.html",
        {
            "page_obj": page_obj,
            "query": query,
            "total_results": paginator.count,
        },
    )


def workshop_detail_view(request, pk):
    workshop = get_object_or_404(Workshop, pk=pk)
    return render(
        request,
        "workshops/workshop_detail.html",
        {"workshop": workshop},
    )


def register_view(request):
    closed_notice = None

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            registration = form.save(commit=False)
            registration.status = Registration.STATUS_PENDING
            registration.save()
            return redirect(
                "workshops:register_success",
                registration_id=registration.registration_id,
            )
    else:
        initial = {}
        workshop_param = request.GET.get("workshop", "").strip()
        if workshop_param.isdigit():
            selected = Workshop.objects.filter(pk=int(workshop_param)).first()
            if selected:
                if selected.registration_open:
                    initial["workshop"] = selected
                else:
                    closed_notice = (
                        f"Registration for '{selected.title}' ({selected.workshop_code}) is currently closed. "
                        "Please select an open workshop below."
                    )
        form = RegistrationForm(initial=initial)

    return render(
        request,
        "workshops/register.html",
        {
            "form": form,
            "closed_notice": closed_notice,
        },
    )


def register_success_view(request, registration_id):
    registration = get_object_or_404(
        Registration.objects.select_related("workshop"),
        registration_id=registration_id.strip().upper(),
    )
    return render(
        request,
        "workshops/register_success.html",
        {"registration": registration},
    )


def registration_status_view(request):
    registration = None
    not_found_id = None

    if request.method == "POST":
        form = StatusLookupForm(request.POST)
        if form.is_valid():
            ref_id = form.cleaned_data["registration_id"]
            registration = (
                Registration.objects.select_related("workshop")
                .filter(registration_id=ref_id)
                .first()
            )
            if not registration:
                not_found_id = ref_id
    else:
        form = StatusLookupForm()

    return render(
        request,
        "workshops/registration_status.html",
        {
            "form": form,
            "registration": registration,
            "not_found_id": not_found_id,
        },
    )
