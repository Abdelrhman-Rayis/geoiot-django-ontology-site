from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import render

from .services import load_ontology_data, terms_as_dicts


def ontology_index(request):
    data = load_ontology_data()
    return render(
        request,
        "ontology/home.html",
        {
            "total_terms": data["count"],
            "groups": data["by_type"],
        },
    )


def term_detail(request, slug: str):
    data = load_ontology_data()
    term = data["by_slug"].get(slug)
    if term is None:
        raise Http404("Term not found")
    return render(request, "ontology/term.html", {"term": term})


def terms_json(request):
    data = {
        "base": "http://localhost:8000/ontology/",
        "count": len(terms_as_dicts()),
        "terms": terms_as_dicts(),
    }
    return JsonResponse(data)


def ontology_ttl(request):
    data = load_ontology_data()
    ttl = data["merged_graph"].serialize(format="turtle")
    return HttpResponse(str(ttl), content_type="text/turtle; charset=utf-8")
