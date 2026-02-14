from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from .models import Book
from .forms import BookForm
from django.conf import settings
import os

def book_list(request):
    books = Book.objects.all()
    return render(request, "book_list.html", {'books': books})

def book_detail(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    return render(request, "book_detail.html", {"book": book})

def search_books(request):
    query = request.GET.get("q", '')
    query = query.strip().lower()

    if query:
        words = query.split()
        filters = Q()
        for word in words:
            filters |= Q(title__icontains=word)
        books = Book.objects.filter(filters)
    else:
        books = []
    return render(request, "search_books.html", {"books": books})

def create_book(request):
    if request.method == "POST":
        form = BookForm(request.POST, request.FILES)

        if form.is_valid():
            title = form.cleaned_data['title']
            author = form.cleaned_data['author']
            published_date = form.cleaned_data['published_date']
            description = form.cleaned_data['description']
            image = form.cleaned_data.get('image')
            filename = None

            if image:
                ext = os.path.splitext(image.name)[1]
                filename = f"{title}{ext}"
                static_path = os.path.join(settings.BASE_DIR, 'liba', 'static')
                file_path = os.path.join(static_path, filename)
                with open(file_path, 'wb+') as f:
                    for chunk in image.chunks():
                        f.write(chunk)
            book = Book(
                title=title,
                author=author,
                published_date=published_date,
                description=description,
                img_src=filename
            )
            book.save()
            return redirect("book_list")
    else:
        form = BookForm()

    return render(request, "create_book.html", {"form": form})
