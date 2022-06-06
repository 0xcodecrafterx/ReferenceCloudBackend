from django.conf import settings
from django.db import models
from django.utils.translation import gettext as _

from safedelete.models import SOFT_DELETE_CASCADE

from referencecloud.apps.company.queryset import CompanyQuerySet
from referencecloud.apps.core.models import BaseModel


class CompanyIndustry(BaseModel):
    name = models.CharField(max_length=255, unique=True)


class Company(BaseModel):
    """Top level company model."""

    class Size(models.TextChoices):
        SMALL_50 = "S5", _("11-50")
        SMALL_200 = "S2", _("51-200")
        MEDIUM_500 = "M5", _("201-500")
        MEDIUM_1000 = "M1", _("501-1000")
        LARGE_5000 = "LG5", _("1001-5000")
        LARGE_10000 = "LG1", _("5001-10,000")
        ENTERPRISE = "ENT", _("10,000+")

    class Industry(models.IntegerChoices):
        ACCOUNTING = 1, _("Accounting")
        AIRLINES_AVIATION = 2, _("Airlines/Aviation")
        ALTERNATIVE_DISPUTE_RESOLUTION = 3, _("Alternative Dispute Resolution")
        ALTERNATIVE_MEDICINE = 4, _("Alternative Medicine")
        ANIMATION = 5, _("Animation")
        APPAREL_AND_FASHION = 6, _("Apparel & Fashion")
        ARCHITECTURE_AND_PLANNING = 7, _("Architecture & Planning")
        ARTS_AND_CRAFTS = 8, _("Arts & Crafts")
        AUTOMOTIVE = 9, _("Automotive")
        AVIATION_AND_AEROSPACE = 10, _("Aviation & Aerospace")
        BANKING = 11, _("Banking")
        BIOTECHNOLOGY = 12, _("Biotechnology")
        BROADCAST_MEDIA = 13, _("Broadcast Media")
        BUILDING_MATERIALS = 14, _("Building Materials")
        BUSINESS_SUPPLIES_AND_EQUIPMENT = 15, _("Business Supplies & Equipment")
        CAPITAL_MARKETS = 16, _("Capital Markets")
        CHEMICALS = 17, _("Chemicals")
        CIVIC_AND_SOCIAL_ORGANIZATION = 18, _("Civic & Social Organization")
        CIVIL_ENGINEERING = 19, _("Civil Engineering")
        COMMERCIAL_REAL_ESTATE = 20, _("Commercial Real Estate")
        COMPUTER_AND_NETWORK_SECURITY = 21, _("Computer & Network Security")
        COMPUTER_GAMES = 22, _("Computer Games")
        COMPUTER_HARDWARE = 23, _("Computer Hardware")
        COMPUTER_NETWORKING = 24, _("Computer Networking")
        COMPUTER_SOFTWARE = 25, _("Computer Software")
        CONSTRUCTION = 26, _("Construction")
        CONSUMER_ELECTRONICS = 27, _("Consumer Electronics")
        CONSUMER_GOODS = 28, _("Consumer Goods")
        CONSUMER_SERVICES = 29, _("Consumer Services")
        COSMETICS = 30, _("Cosmetics")
        DAIRY = 31, _("Dairy")
        DEFENSE_AND_SPACE = 32, _("Defense & Space")
        DESIGN = 33, _("Design")
        EDUCATION_MANAGEMENT = 34, _("Education Management")
        ELEARNING = 35, _("E-Learning")
        ELECTRICAL_ELECTRONIC_MANUFACTURING = 36, _(
            "Electrical/Electronic Manufacturing"
        )
        ENTERTAINMENT = 37, _("Entertainment")
        ENVIRONMENTAL_SERVICES = 38, _("Environmental Services")
        EVENTS_SERVICES = 39, _("Events Services")
        EXECUTIVE_OFFICE = 40, _("Executive Office")
        FACILITIES_SERVICES = 41, _("Facilities Services")
        FARMING = 42, _("Farming")
        FINANCIAL_SERVICES = 43, _("Financial Services")
        FINE_ART = 44, _("Fine Art")
        FISHERY = 45, _("Fishery")
        FOOD_AND_BEVERAGES = 46, _("Food & Beverages")
        FOOD_PRODUCTION = 47, _("Food Production")
        FUND_RAISING = 48, _("Fund-Raising")
        FURNITURE = 49, _("Furniture")
        GAMBLING_AND_CASINOS = 50, _("Gambling & Casinos")
        GLASS_CERAMICS_AND_CONCRETE = 51, _("Glass, Ceramics & Concrete")
        GOVERNMENT_ADMINISTRATION = 52, _("Government Administration")
        GOVERNMENT_RELATIONS = 53, _("Government Relations")
        GRAPHIC_DESIGN = 54, _("Graphic Design")
        HEALTH_WELLNESS_AND_FITNESS = 55, _("Health, Wellness & Fitness")
        HIGHER_EDUCATION = 56, _("Higher Education")
        HOSPITAL_AND_HEALTH_CARE = 57, _("Hospital & Health Care")
        HOSPITALITY = 58, _("Hospitality")
        HUMAN_RESOURCES = 59, _("Human Resources")
        IMPORT_AND_EXPORT = 60, _("Import & Export")
        INDIVIDUAL_AND_FAMILY_SERVICES = 61, _("Individual & Family Services")
        INDUSTRIAL_AUTOMATION = 62, _("Industrial Automation")
        INFORMATION_SERVICES = 63, _("Information Services")
        INFORMATION_TECHNOLOGY_AND_SERVICES = 64, _("Information Technology & Services")
        INSURANCE = 65, _("Insurance")
        INTERNATIONAL_AFFAIRS = 66, _("International Affairs")
        INTERNATIONAL_TRADE_AND_DEVELOPMENT = 67, _("International Trade & Development")
        INTERNET = 68, _("Internet")
        INVESTMENT_BANKING = 69, _("Investment Banking")
        INVESTMENT_MANAGEMENT = 70, _("Investment Management")
        JUDICIARY = 71, _("Judiciary")
        LAW_ENFORCEMENT = 72, _("Law Enforcement")
        LAW_PRACTICE = 73, _("Law Practice")
        LEGAL_SERVICES = 74, _("Legal Services")
        LEGISLATIVE_OFFICE = 75, _("Legislative Office")
        LEISURE_TRAVEL_AND_TOURISM = 76, _("Leisure, Travel & Tourism")
        LIBRARIES = 77, _("Libraries")
        LOGISTICS_AND_SUPPLY_CHAIN = 78, _("Logistics & Supply Chain")
        LUXURY_GOODS_AND_JEWELRY = 79, _("Luxury Goods & Jewelry")
        MACHINERY = 80, _("Machinery")
        MANAGEMENT_CONSULTING = 81, _("Management Consulting")
        MARITIME = 82, _("Maritime")
        MARKET_RESEARCH = 83, _("Market Research")
        MARKETING_AND_ADVERTISING = 84, _("Marketing & Advertising")
        MECHANICAL_OR_INDUSTRIAL_ENGINEERING = 85, _(
            "Mechanical or Industrial Engineering"
        )
        MEDIA_PRODUCTION = 86, _("Media Production")
        MEDICAL_DEVICES = 87, _("Medical Devices")
        MEDICAL_PRACTICE = 88, _("Medical Practice")
        MENTAL_HEALTH_CARE = 89, _("Mental Health Care")
        MILITARY = 90, _("Military")
        MINING_AND_METALS = 91, _("Mining & Metals")
        MOTION_PICTURES_AND_FILM = 92, _("Motion Pictures & Film")
        MUSEUMS_AND_INSTITUTIONS = 93, _("Museums & Institutions")
        MUSIC = 94, _("Music")
        NANOTECHNOLOGY = 95, _("Nanotechnology")
        NEWSPAPERS = 96, _("Newspapers")
        NON_PROFIT_ORGANIZATION_MANAGEMENT = 97, _("Non-Profit Organization Management")
        OIL_AND_ENERGY = 98, _("Oil & Energy")
        ONLINE_MEDIA = 99, _("Online Media")
        OUTSOURCING_OFFSHORING = 100, _("Outsourcing/Offshoring")
        PACKAGE_FREIGHT_DELIVERY = 101, _("Package/Freight Delivery")
        PACKAGING_AND_CONTAINERS = 102, _("Packaging & Containers")
        PAPER_AND_FOREST_PRODUCTS = 103, _("Paper & Forest Products")
        PERFORMING_ARTS = 104, _("Performing Arts")
        PHARMACEUTICALS = 105, _("Pharmaceuticals")
        PHILANTHROPY = 106, _("Philanthropy")
        PHOTOGRAPHY = 107, _("Photography")
        PLASTICS = 108, _("Plastics")
        POLITICAL_ORGANIZATION = 109, _("Political Organization")
        PRIMARY_SECONDARY_EDUCATION = 110, _("Primary/Secondary Education")
        PRINTING = 111, _("Printing")
        PROFESSIONAL_TRAINING_AND_COACHING = 112, _("Professional Training & Coaching")
        PROGRAM_DEVELOPMENT = 113, _("Program Development")
        PUBLIC_POLICY = 114, _("Public Policy")
        PUBLIC_RELATIONS_AND_COMMUNICATIONS = 115, _(
            "Public Relations & Communications"
        )
        PUBLIC_SAFETY = 116, _("Public Safety")
        PUBLISHING = 117, _("Publishing")
        RAILROAD_MANUFACTURE = 118, _("Railroad Manufacture")
        RANCHING = 119, _("Ranching")
        REAL_ESTATE = 120, _("Real Estate")
        RECREATIONAL_FACILITIES_AND_SERVICES = 121, _(
            "Recreational Facilities & Services"
        )
        RELIGIOUS_INSTITUTIONS = 122, _("Religious Institutions")
        RENEWABLES_AND_ENVIRONMENT = 123, _("Renewables & Environment")
        RESEARCH = 124, _("Research")
        RESTAURANTS = 125, _("Restaurants")
        RETAIL = 126, _("Retail")
        SECURITY_AND_INVESTIGATIONS = 127, _("Security & Investigations")
        SEMICONDUCTORS = 128, _("Semiconductors")
        SHIPBUILDING = 129, _("Shipbuilding")
        SPORTING_GOODS = 130, _("Sporting Goods")
        SPORTS = 131, _("Sports")
        STAFFING_AND_RECRUITING = 132, _("Staffing & Recruiting")
        SUPERMARKETS = 133, _("Supermarkets")
        TELECOMMUNICATIONS = 134, _("Telecommunications")
        TEXTILES = 135, _("Textiles")
        THINK_TANKS = 136, _("Think Tanks")
        TOBACCO = 137, _("Tobacco")
        TRANSLATION_AND_LOCALIZATION = 138, _("Translation & Localization")
        TRANSPORTATION_TRUCKING_RAILROAD = 139, _("Transportation/Trucking/Railroad")
        UTILITIES = 140, _("Utilities")
        VENTURE_CAPITAL_AND_PRIVATE_EQUITY = 141, _("Venture Capital & Private Equity")
        VETERINARY = 142, _("Veterinary")
        WAREHOUSING = 143, _("Warehousing")
        WHOLESALE = 144, _("Wholesale")
        WINE_AND_SPIRITS = 145, _("Wine & Spirits")
        WIRELESS = 146, _("Wireless")
        WRITING_AND_EDITING = 147, _("Writing & Editing")

    _safedelete_policy = SOFT_DELETE_CASCADE
    name = models.CharField(max_length=255, help_text=_("Company name, max 255 chars"))
    size = models.CharField(
        max_length=4, choices=Size.choices, help_text=_("What size is your company?")
    )
    industry = models.ForeignKey(
        CompanyIndustry,
        help_text=_("Which industry do you belong to?"),
        on_delete=models.PROTECT
    )
    updated_by = models.ForeignKey(
        "accounts.User",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="company_updated",
        help_text=_("User who updated this company."),
    )

    objects = CompanyQuerySet.as_manager()

    @property
    def allowed_asset_count(self):
        """
        This can later be replaced by a subscription model latest.
        :return: int count of customer assets this customer is allowed
        """
        return settings.ASSET_COUNT

    class Meta:
        verbose_name = _("company")
        verbose_name_plural = _("companies")

    def __repr__(self):
        """repr() for class object."""
        return f"<Company: {self.id} - {self.name}>"

    __str__ = __repr__
