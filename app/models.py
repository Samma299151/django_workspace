from django.db import models

# Create your models here.
# 得意先テーブルモデル
class Customer(models.Model):
    customer_code = models.CharField(max_length=6, primary_key=True)
    customer_name = models.CharField(max_length=20)
    customer_telno = models.CharField(max_length=13)
    customer_postalcode = models.CharField(max_length=8)
    customer_address = models.CharField(max_length=40)
    discount_rate = models.IntegerField(default=0)
    delete_flag = models.IntegerField(default=0)
    class Meta:
        db_table = 'customer'

# 従業員テーブルモデル
class Employee(models.Model):
    employee_no = models.CharField(max_length=6, primary_key=True)
    employee_name = models.CharField(max_length=10)
    password = models.CharField(max_length=8)
    class Meta:
        db_table = 'employee'