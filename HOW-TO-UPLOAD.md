# How to put the new hero on your website

You need only ONE file: `public_html/index.html`. Your photo stays exactly where it is.

## Step by step (cPanel File Manager)

1. Log in to your web host (the place you pay for your website).
2. Click **File Manager**.
3. Double-click the folder named **public_html**.
4. Check that you can see a folder called **img**, and that inside it is
   **hero-christmas-san-antonio.webp**. (Don't move it. It is already in the right place.)
5. Go back to **public_html**.
6. If there is already a file called **index.html**, right-click it, choose **Rename**,
   and call it **index-old.html**. This is your backup.
7. Click **Upload** at the top.
8. Choose the **index.html** file from this project and upload it.
9. Open your website in a browser. The photo should now fill the whole screen with the headline on top.

## Changing the words

Right-click **index.html** in File Manager, then **Edit**. Find these lines and change only the words:

- `Holiday Season 2026`: the small gold label
- `Christmas in <span>San Antonio</span>`: the big headline (the gold part is between `<span>` and `</span>`)
- `Millions of twinkling lights...`: the sentence under the headline
- `See Holiday Events` / `Plan Your Visit`: the two buttons
- `alt="San Antonio River Walk..."`: the photo description Google reads. Make it describe your actual photo.

Click **Save Changes**. Done.

## If the photo doesn't show

The file name must match exactly, including lowercase letters:
`img/hero-christmas-san-antonio.webp`

## How the site is built (for whoever edits it next)

- Page text lives in `src/fragments/` (one file per page, blog posts in `src/fragments/posts/`).
- Run `python3 src/build.py` to rebuild every page in `public_html/` with the shared hero, menu and footer.
- Pushing to GitHub uploads `public_html/` to the live site automatically.
