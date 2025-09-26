from django.shortcuts import render,redirect
from django.views import View
from django.contrib import messages
from shop.models import Category, Product
from shop.forms import SignupForm,LoginForm

from shop.forms import CategoryForm, ProductForm

from shop.forms import StockForm


# Create your views here.
class CategoryView(View):
    def get(self,request):
        c=Category.objects.all()
        context={'category':c}
        return render(request,'categories.html',context)
class ProductView(View):
    def get(self, request,i):
        c=Category.objects.get(id=i)
        context={'category' : c}
        return render(request, 'products.html',context)
class ProductDetail(View):
    def get(self,request,i):
        c=Product.objects.get(id=i)
        context={'product':c}
        return render(request,'productdetail.html',context)


class Register(View):
    def get(self,request):
        form_instance=SignupForm()
        return render(request,'register.html',{'form':form_instance})
    def post(self,request):
        form_instance=SignupForm(request.POST)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:categories')
        return render(request,'register.html', {'form': form_instance})


from django.contrib.auth import authenticate, login, logout


class Userlogin(View):
    def post(self,request):
        form_instance = LoginForm(request.POST)
        if form_instance.is_valid():
            name=form_instance.cleaned_data['username']
            pwd=form_instance.cleaned_data['password']
            user=authenticate(username=name,password=pwd)#returns user object if entered username and password are correct
                                                         #else returns none
            if user and user.is_superuser == True: # if user exists
                login(request,user) #starts a new session with current user
                print("valid")
                return redirect('shop:categories')
            elif user and user.is_superuser == False:
                login(request,user)
                return redirect('shop:categories')
            else:#if user does not exist
                # print("invalid")
                messages.error(request,'invalid')
                return render(request,'login.html',{'form':form_instance})

    def get(self,request):
        form_instance=LoginForm()
        return render(request,'login.html',{'form':form_instance})

class Userlogout(View):
    def get(self,request):
       logout(request)
       return redirect('shop:login')

class AddCategory(View):
    def get(self, request):
        form_instance=CategoryForm()
        return render(request,'addcategory.html',{'form':form_instance})
    def post(self,request ):
        form_instance=CategoryForm(request.POST, request.FILES)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:categories')


from django.contrib.auth.mixins import LoginRequiredMixin,UserPassesTestMixin
class AddProduct(LoginRequiredMixin,UserPassesTestMixin,View):

    def test_func(self):
        # Only superusers allowed
        return self.request.user.is_superuser

    def get(self, request):
        form_instance=ProductForm()
        return render(request,'addproduct.html',{'form':form_instance})
    def post(self,request ):
        form_instance=ProductForm(request.POST, request.FILES)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:categories')
class AddStock(View):
    def get(self, request,i):
        p = Product.objects.get(id=i)
        form_instance= StockForm(instance=p)
        return render(request, 'addstock.html', {'form': form_instance})

    def post(self, request,i):
        p = Product.objects.get(id=i)
        form_instance = StockForm(request.POST, instance=p)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:categories')
