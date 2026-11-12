from django import forms

# 得意先検索用フォーム
class CustomerSearchForm(forms.Form):
    customer_code = forms.CharField(max_length=6, label='得意先コード')

# ログイン用フォーム
class UserLoginForm(forms.Form):
    employee_no = forms.CharField(max_length=6, label="従業員番号")
    password = forms.CharField(max_length=8, label="パスワード")