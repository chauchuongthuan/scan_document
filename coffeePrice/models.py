from django.db import models

class CurrencyUSDToVND(models.Model):
    date = models.DateField(unique=True, primary_key=True)
    vcb_cash_buying = models.FloatField()
    vcb_telegraphic_buying = models.FloatField()
    vcb_selling = models.FloatField()
    gov_currency = models.FloatField()
    gov_difference_with_vcb = models.FloatField()

    class Meta:
        ordering = ['date']
        verbose_name = 'CurrencyUSDToVND'
        verbose_name_plural = 'CurrencyUSDToVND'
        db_table = 'currency_usd_to_vnd'

class CurrencyUSDToBRL(models.Model):
    date = models.DateField(unique=True, primary_key=True)
    brl_buy = models.FloatField(null=True, blank=True)
    brl_sell = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ['date']
        verbose_name = 'CurrencyUSDToBRL'
        verbose_name_plural = 'CurrencyUSDToBRL'
        db_table = 'currency_usd_to_brl'

class DomesticCoffeePrice(models.Model):
    date = models.DateField(unique=True, primary_key=True)
    brazil = models.FloatField(null=True, blank=True)
    vn_dak_lak = models.FloatField(null=True, blank=True)
    vn_lam_dong = models.FloatField(null=True, blank=True)
    vn_gia_lai = models.FloatField(null=True, blank=True)
    vn_dak_nong = models.FloatField(null=True, blank=True)
    uganda_screen_18 = models.FloatField(null=True, blank=True)
    uganda_screen_15 = models.FloatField(null=True, blank=True)
    uganda_screen_12 = models.FloatField(null=True, blank=True)
    uganda_bugisu_aa = models.FloatField(null=True, blank=True)
    uganda_bugisu_a = models.FloatField(null=True, blank=True)
    uganda_bugisu_pb = models.FloatField(null=True, blank=True)
    uganda_bugisu_b = models.FloatField(null=True, blank=True)
    uganda_wugar = models.FloatField(null=True, blank=True)
    uganda_drugar = models.FloatField(null=True, blank=True)
    uganda_kiboko = models.FloatField(null=True, blank=True)
    uganda_faq = models.FloatField(null=True, blank=True)
    uganda_arabica_parchment = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ['date']
        verbose_name = 'DomesticCoffeePrice'
        verbose_name_plural = 'DomesticCoffeePrice'
        db_table = 'domestic_coffee_price'

class Currency(models.Model):
    code = models.CharField(max_length=3, primary_key=True)
    name = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = 'Currency'
        verbose_name_plural = 'Currencies'
        db_table = 'currency'

class Country(models.Model):
    name = models.CharField(max_length=100, primary_key=True)
    currency = models.ForeignKey(
        Currency, 
        on_delete=models.CASCADE, 
        related_name='countries'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = 'Country'
        verbose_name_plural = 'Countries'
        db_table = 'country'

class ExchangeRate(models.Model):
    id = models.AutoField(primary_key=True)
    date = models.DateField(db_index=True)
    base_currency = models.ForeignKey(
        Currency, 
        on_delete=models.CASCADE, 
        related_name='base_rates',
        default='USD'
    )
    target_currency = models.ForeignKey(
        Currency, 
        on_delete=models.CASCADE, 
        related_name='rates'
    )

    buy_rate = models.DecimalField(null=True, blank=True, max_digits=20, decimal_places=6)
    sell_rate = models.DecimalField(null=True, blank=True, max_digits=20, decimal_places=6)
    
    class Meta:
        ordering = ['date', 'target_currency']
        constraints = [
            models.UniqueConstraint(
                fields=['date', 'base_currency', 'target_currency'], 
                name='unique_daily_exchange_rate_usd'
            )
        ]
        verbose_name = 'ExchangeRate'
        verbose_name_plural = 'ExchangeRate'
        db_table = 'exchange_rate'

class CoffeeDiff(models.Model):
    id = models.AutoField(primary_key=True)
    date = models.DateField(null=True, blank=True)
    region = models.CharField(max_length=100, blank=True)
    grade = models.CharField(max_length=100, blank=True)
    diff = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ['id']
        verbose_name = 'CoffeeDiff'
        verbose_name_plural = 'CoffeeDiff'
        db_table = 'coffee_diff'

class Pepper(models.Model):
    id = models.AutoField(primary_key=True)
    date = models.DateField(null=True, blank=True)
    gia_lai = models.FloatField(null=True, blank=True)
    br_vt = models.FloatField(null=True, blank=True)
    dak_lak = models.FloatField(null=True, blank=True)
    binh_phuoc = models.FloatField(null=True, blank=True)
    dak_nong = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ['id']
        verbose_name = 'Pepper'
        verbose_name_plural = 'Pepper'
        db_table = 'pepper'

class Fertilizer(models.Model):
    id = models.AutoField(primary_key=True)
    date = models.DateField(null=True, blank=True)
    type = models.CharField(max_length=100, blank=True)
    price = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ['id']
        verbose_name = 'Fertilizer'
        verbose_name_plural = 'Fertilizer'
        db_table = 'fertilizer'

class Petrol(models.Model):
    id = models.AutoField(primary_key=True)
    date = models.DateField(null=True, blank=True)
    type = models.CharField(max_length=100, blank=True)
    price = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ['id']
        verbose_name = 'Petrol'
        verbose_name_plural = 'Petrol'
        db_table = 'petrol'