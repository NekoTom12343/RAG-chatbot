from langchain_community.document_loaders import DirectoryLoader, UnstructuredFileLoader

loader = DirectoryLoader(
    "./papers", glob="**/*.pdf", 
    show_progress=True, 
    loader_cls=UnstructuredFileLoader,
    use_multithreading=True
)

docs = loader.load() 

print(docs)
print(len(docs))