
import mimetypes
import os
import zipfile
from urllib.parse import urlparse

import requests

OUTPUT_DIR = "service-card-images"
ZIP_NAME = "service-card-images.zip"

CONTENT_TYPE_EXTENSIONS = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
    "image/svg+xml": ".svg",
    "image/avif": ".avif",
}

IMAGES = [
    {
        "number": 1,
        "url": "https://cdn.zeebiz.com/sites/default/files/2023/08/11/255951-news18-bl-zb.jpg?im=FitAndFill=(448,252)&format=webp&quality=medium",
    },
    {
        "number": 2,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQGiUSgEZIIqNjg4eico5AHSiOCbiCd1qHzTIKsupJmdQ&s=10",
    },
    {
        "number": 3,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQQDWq6-UTHH_Ung-gcjNG_NeJtzgwjKGXgLsxsia1HlA&s=10",
    },
    {
        "number": 4,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQdCLB4SIsA6xliV-QmiWQSl_B1qd6KdTEOliPt3q2SMQ&s=10",
    },
    {
        "number": 5,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQejD3kjCok7q-uo0xEI5FMEY98tBg64uPFQA&s",
    },
    {
        "number": 6,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQf8ousAplZVhqDlvKjp44ktfPWS9oV4kNhSSVogjfnnw&s",
    },
    {
        "number": 7,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQk5bEPNoeFsB7KDWZ9RkociIdfJVkHtDj9__Q45i22SQ&s=10",
    },
    {
        "number": 8,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQpnP1MdjqY_uP9dUnWpfOXc8ZiKvZiD7E4cRizI3aoHA&s=10",
    },
    {
        "number": 9,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQz2NgHWbKYFQ4RakqajH0rOuIi8X9v1g4VFZyWWA_egw&s=10",
    },
    {
        "number": 10,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQzrCscfpuXaC0q01xOrP_S8e9FSwk8oUDhbLfq8Wc-3w&s=10",
    },
    {
        "number": 11,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR8VlfSlbHAyDuPqssrsngob9IGXBUGYPgMmbJcsXHxKQ&s=10",
    },
    {
        "number": 12,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRJ88AbJDvyUnDE0ioNAGLxex5eAu8zo-Qk_pbMcrsJAQ&s=10",
    },
    {
        "number": 13,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRQz21ImEm_C7Et4knuEuffrFZhJvoXY9OzqfaxGnJaFw&s=10",
    },
    {
        "number": 14,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRREdwXU8FrJNhedW8hBENXR-1mwznsfdBTcw5okzHKZw&s=10",
    },
    {
        "number": 15,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRRXi6UJ6uMOVVxvB-f6JUHbFNZmWIz78krSwEauCsmCw&s=10",
    },
    {
        "number": 16,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRSwXxpGnvBZsZ4l3D_grgTV9zk7VzuyRLuCW0il52H6w&s=10",
    },
    {
        "number": 17,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRTK18rl5gCNWBbC-bVrw99zwPQj3eD9jdJGgHFEAEmRA&s=10",
    },
    {
        "number": 18,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRWoJMzud6P1ADUDv33TkVcNAtrAh0stPd0AfccJSEt-w&s=10",
    },
    {
        "number": 19,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRe-Ar2ybKFnu_tECKg5hdNeCCNqcq6OUdgq6SqOFZmDQ&s=10",
    },
    {
        "number": 20,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRehL5785NyVP390I0omj_GrGCP1aM1Cj_SefaKgjav-w&s=10",
    },
    {
        "number": 21,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRfscafGmFTX3YD23_y3y74lG6MhcRarlAUlTaB_njYHA&s=10",
    },
    {
        "number": 22,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRkexluZoD80sgAg8VK4px2pzhIOceROZBi--l1bZlnbQ&s=10",
    },
    {
        "number": 23,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRqJYrFsMes82_b93kIYO67YlwQNTDzo_ga1g&s",
    },
    {
        "number": 24,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRrC2PAyjfXOIUL_zXqM8uzdT-OcBCEmvmVvO9j5HZoUA&s=10",
    },
    {
        "number": 25,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRv3vgWP4tQZ4AHntqQQYhfj7q0R8Oeu1sxkxBfkvMCkQ&s=10",
    },
    {
        "number": 26,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS-rhNnrEheOADTEa930Av6eky1L8T8qp8BIhezE0MtGA&s=10",
    },
    {
        "number": 27,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS44LJB2YHDYDi26OCFL_E-BiNnPyzG7VkDINlwIk-KXQ&s=10",
    },
    {
        "number": 28,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS7VrpJyzKSgo9f_ECNnUt5KpL3V97d8sQCSYIPqj7yXg&s=10",
    },
    {
        "number": 29,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSKDTW8Ns1fxsWWlONbWRST8GpiQqfI9MrSqu1IeqjR3g&s=10",
    },
    {
        "number": 30,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSReoFyBvHW6_cH0VS6EwJVHzORZrmvUUm0Q7wok1D3yg&s=10",
    },
    {
        "number": 31,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSS-XtLl17rm_8-4gayPy9aeX66hfJ6h8wk28LXjWgJyA&s=10",
    },
    {
        "number": 32,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSZw2-dYsLcYDV9fqY1uP4NNRlVhaqYJnHwTLHAJZ4pig&s=10",
    },
    {
        "number": 33,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSa0NywsHqngA0_7jja2LHv0VN2sE3Kh3zlJg&s",
    },
    {
        "number": 34,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSauS7pnW6DEs-LV82pPEx3KGYhdQv-v9r3QvOwERVbeQ&s=10",
    },
    {
        "number": 35,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSd6znofTZq_CB74UsvZQUPR4OoDIMhXyL0E4B-3DshXA&s",
    },
    {
        "number": 36,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSgF1nIzicIUc5O7h7QrxpiB0fSRmQj4sfeqDMC1dtHUw&s=10",
    },
    {
        "number": 37,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSglJlAikAM-hY0AgrF1Ss2Ctg9yaeVRF1KIUg3zVwzgQ&s=10",
    },
    {
        "number": 38,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSjXfhirANoTZupqrehVfR3RqgrBx7owZLyAfD2tidQ_g&s=10",
    },
    {
        "number": 39,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSokATgHoDIZ2Aqmj46m6gMdYFxL1W8kHQ95XNdUo6LWA&s=10",
    },
    {
        "number": 40,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSwk3SOdaC-4j3PZXM_C8mssE1tk-RAXnRswRHSQ6syHQ&s=10",
    },
    {
        "number": 41,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSwnTw4vEvOYtbjdeo9PPMsdz96zPq_rOUhqyGmp9N_cg&s=10",
    },
    {
        "number": 42,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT-IgCbAyoivtvwzaCT6bi-Ac9GFf2eS0U3uoeUFnDwLA&s=10",
    },
    {
        "number": 43,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT4JCVGJG7nsEksALCo6oPq5_lBaMeWm35MPODr58FPjQ&s=10",
    },
    {
        "number": 44,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT7-l0SSw1LsSjb4wLlANeHGPwqpqPfKHqP3F_rO53XcA&s=10",
    },
    {
        "number": 45,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTG9gD7RyoutPktxHaeged7_5n2sguJW5sTUDVDwrxRVQ&s=10",
    },
    {
        "number": 46,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTN9NmQaCW0iGhe9f4pbIUoR1N-oFqrkln8rmpfWaX6yA&s=10",
    },
    {
        "number": 47,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT_OlmKqQ235dTmnsvRBa-1WLbYtGcMjpcksFjTuq7RFw&s=10",
    },
    {
        "number": 48,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTbwMXkuBj1f_J4peUMmFO8-S-J1yprasE3_Q&s",
    },
    {
        "number": 49,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTj0vbV7twjgN6DbCshu5wHtC2K5KgDLBTpXLwqFCcvng&s=10",
    },
    {
        "number": 50,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTkvS0vJJtNcXCWtDEQl4ZDaJYox0brSh_eyVtazfEQ5Q&s=10",
    },
    {
        "number": 51,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTtHgNmSIurwQjS1Oq6KKwkz5L-1nk_umqE3ONGmAtxUg&s=10",
    },
    {
        "number": 52,
        "url": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTvZ7LcIPtyR0kkwjDjaTyKGeXGK6_M2ZtMYyMuPn19sg&s=10",
    },
    {
        "number": 53,
        "url": "https://images.unsplash.com/photo-1512314889357-e157c22f938d?q=80&w=800&auto=format&fit=crop",
    },
    {
        "number": 54,
        "url": "https://images.unsplash.com/photo-1523240795612-9a054b0db644?q=80&w=800&auto=format&fit=crop",
    },
    {
        "number": 55,
        "url": "https://images.unsplash.com/photo-1526304640581-d334cdbbf45e?q=80&w=800&auto=format&fit=crop",
    },
    {
        "number": 56,
        "url": "https://images.unsplash.com/photo-1540910419892-f0c74b0e53b3?q=80&w=800&auto=format&fit=crop",
    },
    {
        "number": 57,
        "url": "https://images.unsplash.com/photo-1544016768-982d1554f0b9?q=80&w=800&auto=format&fit=crop",
    },
    {
        "number": 58,
        "url": "https://images.unsplash.com/photo-1550565118-3a14e8d0386f?q=80&w=800&auto=format&fit=crop",
    },
    {
        "number": 59,
        "url": "https://images.unsplash.com/photo-1554224155-8d04cb21cd6c?q=80&w=800&auto=format&fit=crop",
    },
    {
        "number": 60,
        "url": "https://images.unsplash.com/photo-1557683316-973673baf926?q=80&w=800&auto=format&fit=crop",
    },
    {
        "number": 61,
        "url": "https://images.unsplash.com/photo-1633155545258-299965d2124e?q=80&w=800&auto=format&fit=crop",
    },
    {
        "number": 62,
        "url": "https://suhanaservicecentre.in/_next/image?url=%2Flogo.png&w=1080&q=75",
    },
    {
        "number": 63,
        "url": "https://suhanaservicecentre.in/_next/image?url=%2Flogo.png&w=1200&q=75",
    },
    {
        "number": 64,
        "url": "https://suhanaservicecentre.in/_next/image?url=%2Flogo.png&w=1920&q=75",
    },
    {
        "number": 65,
        "url": "https://suhanaservicecentre.in/_next/image?url=%2Flogo.png&w=2048&q=75",
    },
    {
        "number": 66,
        "url": "https://suhanaservicecentre.in/_next/image?url=%2Flogo.png&w=3840&q=75",
    },
    {
        "number": 67,
        "url": "https://suhanaservicecentre.in/_next/image?url=%2Flogo.png&w=640&q=75",
    },
    {
        "number": 68,
        "url": "https://suhanaservicecentre.in/_next/image?url=%2Flogo.png&w=750&q=75",
    },
    {
        "number": 69,
        "url": "https://suhanaservicecentre.in/_next/image?url=%2Flogo.png&w=828&q=75",
    },
    {
        "number": 70,
        "url": "https://suhanaservicecentre.in/service-card-images/10.jpeg",
    },
    {
        "number": 71,
        "url": "https://suhanaservicecentre.in/service-card-images/11.jpg",
    },
    {
        "number": 72,
        "url": "https://suhanaservicecentre.in/service-card-images/13.jpeg",
    },
    {
        "number": 73,
        "url": "https://suhanaservicecentre.in/service-card-images/16.jpeg",
    },
    {
        "number": 74,
        "url": "https://suhanaservicecentre.in/service-card-images/21.jpeg",
    },
    {
        "number": 75,
        "url": "https://suhanaservicecentre.in/service-card-images/22.jpeg",
    },
    {
        "number": 76,
        "url": "https://suhanaservicecentre.in/service-card-images/24.jpg",
    },
    {
        "number": 77,
        "url": "https://suhanaservicecentre.in/service-card-images/25.png",
    },
    {
        "number": 78,
        "url": "https://suhanaservicecentre.in/service-card-images/26.webp",
    },
    {
        "number": 79,
        "url": "https://suhanaservicecentre.in/service-card-images/27.jpg",
    },
    {
        "number": 80,
        "url": "https://suhanaservicecentre.in/service-icons/Aadhaar_Logo.svg",
    },
    {
        "number": 81,
        "url": "https://suhanaservicecentre.in/service-icons/Digital-India-Color.svg",
    },
    {
        "number": 82,
        "url": "https://suhanaservicecentre.in/service-icons/Government_of_India_logo.svg",
    },
    {
        "number": 83,
        "url": "https://suhanaservicecentre.in/service-icons/Income-Tax-Department-Black.svg",
    },
    {
        "number": 84,
        "url": "https://suhanaservicecentre.in/service-icons/NVSP-Color.svg",
    },
    {
        "number": 85,
        "url": "https://suhanaservicecentre.in/service-icons/ReserveBankOfIndia_idqucZxAGF_1.svg",
    },
]

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
}


def get_extension(content_type: str, url: str) -> str:
    """Resolve file extension from the HTTP Content-Type header or URL path."""
    mime = content_type.split(";")[0].strip().lower()
    if mime in CONTENT_TYPE_EXTENSIONS:
        return CONTENT_TYPE_EXTENSIONS[mime]

    guessed = mimetypes.guess_extension(mime)
    if guessed:
        return guessed

    path_ext = os.path.splitext(urlparse(url).path)[1].lower()
    return path_ext or ".img"


def download_all() -> None:
    """Download all configured images and bundle them into a ZIP archive."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    downloaded = []

    with requests.Session() as session:
        session.headers.update(HEADERS)

        for item in IMAGES:
            number = item["number"]
            url = item["url"]

            try:
                response = session.get(url, timeout=30)
                response.raise_for_status()

                content_type = response.headers.get("Content-Type", "")
                if not content_type.lower().startswith("image/"):
                    print(f"Skipped #{number}: Not an image ({content_type})")
                    continue

                ext = get_extension(content_type, url)
                filename = f"{number:02d}{ext}"
                path = os.path.join(OUTPUT_DIR, filename)

                with open(path, "wb") as file:
                    file.write(response.content)

                downloaded.append(path)
                print(f"Downloaded: {filename}")

            except requests.RequestException as error:
                print(f"Failed: #{number} - {error}")

    with zipfile.ZipFile(ZIP_NAME, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in downloaded:
            archive.write(path, arcname=os.path.basename(path))

    print(f"\nDownloaded: {len(downloaded)}/{len(IMAGES)}")
    print(f"ZIP created: {ZIP_NAME}")


if __name__ == "__main__":
    download_all()
