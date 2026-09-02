from django.utils.text import slugify

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated,AllowAny

from .models import Blog
from .serializers import BlogSerializer,BlogListSerializer
from rest_framework import status

class CreateBlogView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        user = request.user

        # ==========================================
        # Check User Role
        # ==========================================

        if user.role not in ["USER", "THERAPIST"]:
            return Response(
                {
                    "success": False,
                    "message": "You are not allowed to create a blog.",
                },
                status=403,
            )

        # ==========================================
        # Validate Data
        # ==========================================

        serializer = BlogSerializer(
            data=request.data
        )

        if not serializer.is_valid():

            return Response(
                {
                    "success": False,
                    "message": "Invalid blog data.",
                    "errors": serializer.errors,
                },
                status=400,
            )

        # ==========================================
        # Generate Slug
        # ==========================================

        title = serializer.validated_data["title"]

        base_slug = slugify(title)

        slug = base_slug
        counter = 1

        while Blog.objects.filter(
            slug=slug
        ).exists():

            slug = f"{base_slug}-{counter}"
            counter += 1

        # ==========================================
        # Create Blog
        # ==========================================

        blog = serializer.save(
            author=user,
            slug=slug,
        )

        # ==========================================
        # Response
        # ==========================================

        return Response(
            {
                "success": True,
                "message": "Blog published successfully.",
                "data": BlogSerializer(
                    blog,
                    context={
                        "request": request
                    }
                ).data,
            },
            status=201,
        )
        



class AllBlogView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):

        blogs = Blog.objects.all().order_by("-created_at")

        serializer = BlogSerializer(
            blogs,
            many=True,
            context={"request": request}
        )

        return Response(
            {
                "success": True,
                "message": "Blogs fetched successfully.",
                "data": serializer.data,
            },
            status=200
        )




class BlogDetailsView(APIView):

    permission_classes = [AllowAny]

    def get(self, request, blog_id):

        try:
            blog = Blog.objects.get(id=blog_id)

        except Blog.DoesNotExist:
            return Response(
                {
                    "success": False,
                    "message": "Blog not found.",
                },
                status=404,
            )

        serializer = BlogSerializer(
            blog,
            context={"request": request},
        )

        return Response(
            {
                "success": True,
                "message": "Blog fetched successfully.",
                "data": serializer.data,
            },
            status=200,
        )


class MyBlogListView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        blogs = Blog.objects.filter(
            author=request.user
        ).order_by("-created_at")

        serializer = BlogSerializer(
            blogs,
            many=True,
            context={
                "request": request
            }
        )

        return Response(
            {
                "success": True,
                "message": "Your blogs fetched successfully.",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK
        )