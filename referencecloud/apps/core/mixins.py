class CompanyMixin(object):
    def get_queryset(self):
        """Ensure that objects belong to the company."""
        assert (
            self.queryset is not None
        ), f"{self.__class__.__name__} should include a `queryset` attribute"

        return self.queryset.filter(company=self.request.user.company_id)
