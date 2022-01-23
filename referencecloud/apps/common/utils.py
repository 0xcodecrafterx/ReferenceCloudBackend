class CommonUtil:

    @staticmethod
    def has_valid_image_size(image, max_size=5120000):
        """
        Default allowed sie is 5MB
        """
        if image.size > max_size:
            print(image.size)
            return False
        return True
