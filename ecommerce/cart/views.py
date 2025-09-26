from django.shortcuts import render, redirect
from django.views import View
from cart.models import Cart
from shop.models import Product
from cart.forms import OrderForm
import razorpay
from django.contrib import messages
from cart.models import Order_items


# Create your views here.
class AddtoCart(View):
    def get(self,request,i):
        p=Product.objects.get(id=i)
        u=request.user #logged in user
        try:
            c=Cart.objects.get(user=u,product=p)# if cart object for particular product exists
            c.quantity+=1 # increments by 1
            c.save()
        except:
            c=Cart.objects.create(user=u,product=p,quantity=1) # creates a new record in cart
            c.save()
        return redirect('cart:cartview')

class CartView(View):
    def get(self,request):
        u=request.user
        c=Cart.objects.filter(user=u)
        total=0
        for i in c:
            total+=i.quantity*i.product.price # to find the subtotal sum
        return render(request,'cart.html',{'cart':c, 'total':total})

class CartDecrement(View):
    def get(self,request,i):
        u = request.user
        p = Product.objects.get(id=i)
        try:
            c=Cart.objects.get(user=u, product=p)
            if  c.quantity > 1:
                c.quantity -=1
                c.save()
            else:
                c.delete()

        except:
            pass
        return redirect ('cart:cartview')

class CartRemove(View):
    def get(self,request,i):
        u=request.user
        p=Product.objects.get(id=i)
        c=Cart.objects.get(user=u,product=p)
        c.delete()
        return redirect('cart:cartview')


def check_stock(c):
    stock = True
    for i in c:
        if i.quantity > i.product.stock:
            print(i.product.stock)
            stock = False
            break
    return stock


class CheckOut(View):
    def get(self, request):
        form_instance = OrderForm()
        return render(request, 'checkout.html', {'form': form_instance})

    def post(self,request):
        print(request.POST)
        u = request.user
        form_instance = OrderForm (request.POST)
        if form_instance.is_valid():
            o=form_instance.save(commit = False)
            o.user = u
            o.save()
            c=Cart.objects.filter(user=u)
            stock=check_stock(c)
            print(stock)
            if stock:
                # find total amount
                total=0
                for j in c:
                    total+=j.quantity*j.product.price
                for i in c:# each cart product is added to order_items table
                    ord=Order_items.objects.create(order=o,product=i.product,quantity=i.quantity)
                    ord.save()
                if o.payment_method == "online":
                    #razorpay client connection
                    client = razorpay.Client(auth=('rzp_test_RJvgZUGdZYvQqt','Yk7pXtnxm0mWYJblrMz90yKm'))
                    #place order
                    response_payment = client.order.create(dict(amount=total*100, currency = 'INR'))
                    order_id = response_payment['id'] # order id will come after response payment
                    o.order_id = order_id
                    o.amount = total*100 # paisa changing
                    print(o.amount)
                    o.save()
                    context = {'payment':response_payment}
                    # doing online payment
                    return render(request,'payment.html',context)
                elif o.payment_method == "COD":
                     o.is_ordered = True
                     o.amount = total
                     o.save()
                     items = Order_items.objects.filter(order=o)
                     for i in items:
                         i.product.stock-=i.quantity
                         i.product.save()
                     c.delete()
                     return redirect('shop:categories')
                else:
                    pass
            else:
                 messages.error(request,"Items not available")
                 print("no items")
                 return render(request,'payment.html')

from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from cart.models import Order
from django.contrib.auth.models import User
from django.contrib.auth import login
@method_decorator(csrf_exempt, name="dispatch")
class PaymentSuccess(View):
        def post(self, request,i):
            u= User.objects.get(username=i)
            login(request,u)
            # This will handle Razorpay POST callback
            print(" Payment success POST received:", request.POST)
            response=request.POST #order_id, signature,razorpay payment_id
            # to change the ordered status to true
            # first retrieve the order object whose order_id matches with response order id
            id=response['razorpay_order_id']
            o=Order.objects.get(order_id=id )
            o.is_ordered = True
            o.save()
            # to reduce the stock
            items = Order_items.objects.filter(order=o)
            for i in items:
                i.product.stock -=i.quantity
                i.product.save()
            c = Cart.objects.filter(user=request.user)
            # to delete cart items

            c.delete()
            return render(request,'paymentsuccess.html')

        def get(self, request):
            # Optional, for debugging in browser
            print(" Payment success GET")
            return render(request,'paymentsuccess.html')
class OrderSummary(View):
    def get(self,request):
        u = request.user
        o=Order.objects.filter(user=u,is_ordered = True)
        context = {'orders':o}
        return render(request,'ordersummary.html',context)