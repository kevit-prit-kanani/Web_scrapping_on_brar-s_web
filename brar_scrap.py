import re
import warnings

import requests as req
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning  # type: ignore
from youtube_transcript_api import YouTubeTranscriptApi


warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

sitemap_link = ['https://ranveerbrar.com/recipe_veg-sitemap.xml', 'https://ranveerbrar.com/recipe_nonveg-sitemap.xml','https://ranveerbrar.com/recipe_vegan-sitemap.xml']



def get_links_from_sitemap(sitemap_url):
    res = req.get(sitemap_url)
    soup = BeautifulSoup(res.text, 'lxml')
    link_list = soup.find_all('loc')
    return [str(link)[5:-6] for link in link_list]

id = 'innerpage_content'

def get_vidio_id(url):
    pattern = r'(?:v=|\/)([0-9A-Za-z_-]{11})'
    match = re.search(pattern,url)
    return match.group(1) if match else None

def get_transcript(video_url):
    video_id = get_vidio_id(video_url)
    if not video_id:
        return 'Cound not find video'
    
    try:
        # Fetches the transcript
        
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id=video_id, languages=['en-IN'])
        
        # Join the text segments
        full_text = " ".join([entry.text for entry in transcript])
        return full_text
    
    except Exception as e:
        return f"Error fetching transcript: {str(e)}"


def get_page_details(url = 'https://ranveerbrar.com/recipes/dry-pomegranate-chutney/') -> dict:
    response = req.get(url)
    soup = BeautifulSoup(response.text, 'lxml')
    h1_tag = soup.find('h1').text
    time_div = soup.find('div',class_='recipe_time_left')
    string = time_div.text.split('\n')
    prep_time = string[1].split(':')[1]
    cook_time = string[2].split(':')[1]
    
    recipe_div = soup.find_all('div',class_='recipe_intro_other')
    serving = recipe_div[0].text.split(':')[1]
    cuisine = recipe_div[1].text.split(':')[1]
    ingredient = soup.find('div', class_='ingredients_cont_wrap').text.split('\n')[3:-3]
    c_process = soup.find('div', class_='process_inner_wrap').text.split('\n')[3:-2]
    pattern = re.compile(r'www\.youtube\.com/')
    yt_link = soup.find('a', href=pattern)['href']
    transcipt = get_transcript(yt_link)
    details = {
        'Recipe name' : h1_tag,
        'Preparation Time': prep_time,
        'Cook Time': cook_time,
        'Servings': serving,
        "Cuisine" : cuisine,
        'Ingredients': ingredient,
        "Cooking Process": c_process,
        'YouTube_URL' : yt_link,
        "YoutTube_Transcipt": transcipt
    }
    return details
    
    

    
    

def main(inpt:int):
    recipe_detail_links = []
    res = get_links_from_sitemap(sitemap_link[inpt])
    
    for page_link in res[:2]:
        response = req.get(page_link)
        soup = BeautifulSoup(response.text, 'lxml')
        content = soup.find(id=id)
        for recipe_detail_link in content.select('h4 a'):
            recipe_detail_links.append(recipe_detail_link['href'])
    recipes = []
    for link in recipe_detail_links:
        recipes.append(get_page_details(link))
    if inpt == 0:
        brar_recipes['veg_recipes'] = recipes
    elif inpt == 1:
        brar_recipes['nonveg_recipes'] = recipes
    elif inpt == 2:
        brar_recipes['vegan_recipes'] = recipes
    
brar_recipes = {
    'veg_recipes':[],
    'vegan_recipes':[],
    'nonveg_recipes':[]
}
                

user_input =  [i.strip() for i in set(input("Enter recipe type [veg, nonveg, vegan] (comma sep.) : ").split(','))]

print(user_input)
try:
        
    for ipt in user_input:
        if ipt.strip() == 'veg':
            main(0)
        elif ipt.strip() == 'nonveg':
            main(1)
        elif ipt.strip() == 'vegan':
            main(2)
        else:
            raise Exception  # noqa: TRY002
        
    print(brar_recipes)
except Exception:  # noqa: BLE001
    print('Please Enter Valid input. T-T ')
    
    
    