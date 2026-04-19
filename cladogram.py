try:
    import cgi
except ImportError:
    import sys
    import legacy_cgi
    sys.modules['cgi'] = legacy_cgi

import streamlit as st
from ete3 import NCBITaxa, TreeStyle, NodeStyle
import os

# Initialiseer NCBI database (cached om snelheid te behouden)
@st.cache_resource
def get_ncbi():
    return NCBITaxa()

ncbi = get_ncbi()

def render_tree_to_png(tree):
    # ETE3 rendert naar een bestand; we lezen dit in om in Streamlit te tonen
    img_path = "temp_tree.png"
    ts = TreeStyle()
    ts.show_leaf_name = True
    ts.scale = 20
    
    # Voeg wat styling toe
    nstyle = NodeStyle()
    nstyle["shape"] = "sphere"
    nstyle["size"] = 10
    nstyle["fgcolor"] = "darkred"
    for n in tree.traverse():
        n.set_style(nstyle)

    tree.render(img_path, tree_style=ts)
    return img_path

st.title("🧬 Cladogram Explorer")
st.markdown("Voer wetenschappelijke namen in om een cladogram te genereren via de NCBI database.")

# Gebruikersinvoer
input_names = st.text_area("Soorten (één per regel of komma-gescheiden)", 
                          "Homo sapiens, Pan troglodytes, Canis lupus, Felis catus")

if st.button("Genereer Cladogram"):
    # Splits namen en maak ze schoon
    names = [n.strip() for n in input_names.replace(',', '\n').split('\n') if n.strip()]
    
    try:
        with st.spinner("Data ophalen van NCBI..."):
            # Vertaal namen naar TaxID's
            name_to_taxid = ncbi.get_name_translator(names)
            taxids = [val[0] for val in name_to_taxid.values()]
            
            if not taxids:
                st.error("Geen van de ingevoerde namen zijn gevonden in de database.")
            else:
                # Bouw de boomstructuur
                tree = ncbi.get_topology(taxids)
                
                # Renderen en tonen
                img_path = render_tree_to_png(tree)
                st.image(img_path, caption="Gegenereerd Cladogram", use_container_width=True)
                
                # Download knop
                with open(img_path, "rb") as file:
                    st.download_button("Download Afbeelding", file, "cladogram.png", "image/png")
    
    except Exception as e:
        st.error(f"Fout bij het genereren van de boom: {e}")
