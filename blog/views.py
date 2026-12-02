from django.shortcuts import render, get_object_or_404
from django.template import context
from django.urls import reverse
from .models import Posts
from django.views.generic import ListView
from .forms import CommentForm
from django.views import View 
from django.http import HttpResponseRedirect, request

class StartingPageView(ListView):
    template_name = "blog/index.html"
    model = Posts
    ordering = ["-date"]
    context_object_name = "posts"
    
    def get_queryset(self):
        queryset = super().get_queryset()
        data = queryset[:3]
        return data


# Create your views here.
# def starting_page(request):
    #latest_posts = Posts.objects.all().order_by("-date")[:3]
    #return render(request, "blog/index.html",{
      #  "posts" : latest_posts})



class AllPostsView(ListView):
    template_name = "blog/all-posts.html"
    model = Posts
    ordering = ["-date"]
    context_object_name = "all_posts"
    

# def all_posts(request):
    #all_posts = Posts.objects.all().order_by("-date")
    #return render(request, "blog/all-posts.html", {
     #   "all_posts": all_posts})


#def posts_detail(request, slug):
    #post_detail = get_object_or_404(Posts, slug=slug) #the rights its argument of function, the left of model
    #return render(request, "blog/post-detail.html", {
        #"post":post_detail,
        #
        # 
        # 
#"post_tags":post_detail.tags.all()

class PostsDetailView(View):
   
    def is_stored_post(self, request, post_id):
        stored_posts = request.session.get("stored_posts")
        if stored_posts is not None:
            is_saved_for_later = post_id in stored_posts
        else:
            is_save_for_later = False
        
        return is_saved_for_later
    
    
    def get(self, request, slug):
        comment_form = CommentForm()
        # ORIGEM DO SLUG: vem da URL /posts/<slug>, capturado no parametro slug.
        # PRIMEIRO slug: campo SlugField do modelo Posts usado na consulta.
        # SEGUNDO slug: valor recebido da URL usado para buscar o post correspondente.
        post = Posts.objects.get(slug=slug)
        
        context = {
            "post": post,
            "post_tags": post.tags.all(),
            "comment_form": comment_form,
            "comments": post.comments.all().order_by("-id"),
            "is_saved_for_later": self.is_stored_post(request, post.id)
        }
        return render(request, "blog/post-detail.html", context)

    def post(self, request, slug):
        # RECEBER: os campos preenchidos pelo usuario chegam em request.POST.
        comment_form = CommentForm(request.POST)

        # IDENTIFICAR: o slug da URL diz em qual post o comentario foi feito.
        post = Posts.objects.get(slug=slug)

        # VALIDAR: so salva o comentario se os dados do formulario estiverem corretos.
        if comment_form.is_valid():
            # PREPARAR: cria o comentario sem grava-lo ainda.
            comment = comment_form.save(commit=False)

            # VINCULAR: informa a qual post este comentario pertence, a partir da instaciação do banco de dados.
            comment.post = post 
            # SALVAR: grava o comentario ja associado ao post.
            comment.save()

            # REDIRECIONAR: volta ao post para evitar reenviar o formulario ao atualizar.
            return HttpResponseRedirect(reverse("post-detail-page", args=[slug]))
        
        # Se houver erros, mostra a mesma pagina mantendo os dados e erros do formulario.
        context = {
                    "post": post,
                    "post_tags": post.tags.all(),
                    "comment_form": comment_form,
                    "comments": post.comments.all().order_by("-id"),
                    "is_saved_for_later": self.is_stored_post(request, post.id)
                }
        return render(request, "blog/post-detail.html", context)


class ReadLaterView(View):
    def get(self, request):
        stored_posts = request.session.get("stored_posts")
        
        context = {}
        
        if stored_posts is None or len(stored_posts) == 0:
            context["posts"] = []
            context["has_posts"] = False
        else:
            posts = Posts.objects.filter(id__in=stored_posts)
            context["posts"] = posts
            context["has_posts"] = True
        
        return render(request, "blog/stored-posts.html", context)   
        
    def post(self, request):
        stored_posts = request.session.get("stored_posts")

        if stored_posts is None:
            stored_posts = []

        post_id = int(request.POST["post_id"])

        if post_id not in stored_posts:
            stored_posts.append(post_id)
        else:
            stored_posts.remove(post_id)

        request.session["stored_posts"] = stored_posts
        return HttpResponseRedirect(reverse("read-later"))