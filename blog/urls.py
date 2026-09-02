from django.urls import path

from .views import CreateBlogView,AllBlogView,BlogDetailsView,MyBlogListView


urlpatterns = [

    path(
        "create/",
        CreateBlogView.as_view(),
        name="create-blog",
    ),
    path("all/",AllBlogView.as_view()),
    path('details/<uuid:blog_id>/',BlogDetailsView.as_view()),
    path('my-blogs/',MyBlogListView.as_view()),

]