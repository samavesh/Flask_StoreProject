from flask.views import MethodView
from flask_smorest import Blueprint, abort
from sqlalchemy.exc import SQLAlchemyError

from ..db import db
from ..models import TagModel, StoreModel, ItemModel
from ..schemas import TagSchema, TagAndItemSchema

blp = Blueprint("Tags", "tags", description="Operations on tags")


@blp.route("/store/<int:store_id>/tag")
class TagsInStore(MethodView):

    @blp.response(200, TagSchema(many=True))
    def get(self, store_id):
        store = StoreModel.query.get_or_404(store_id)          # Instead of querying the TagModel directly, we first retrieve the StoreModel instance using the provided store_id. If the store with the given ID does not exist, a 404 error is raised. Once we have the store instance, we can access its associated tags through the relationship defined in the StoreModel. The tags are then returned as a list of TagSchema objects, which will be serialized and sent back in the response. It is because of ORM relationship between StoreModel and TagModel. The tags are accessed through the store instance, which allows us to retrieve all the tags associated with that particular store.
        return store.tags.all()


    @blp.arguments(TagSchema)
    @blp.response(201, TagSchema)
    def post(self, tag_data, store_id):

        # Below code is commented out as name is already set to unique = True in tag model.

        # if TagModel.query.filter(TagModel.store_id == store_id, TagModel.name == tag_data["name"]).first():            # The if statement checks if a tag with the same name already exists in the specified store. It queries the TagModel table, filtering by the store_id and the name of the tag provided in the tag_data. If a matching tag is found, it means that a tag with that name already exists in that store.
        #     abort(400, message="A tag with that name already exists in that store.")

        tag = TagModel(**tag_data, store_id=store_id)
        try:
            db.session.add(tag)
            db.session.commit()
        except SQLAlchemyError as e:
            abort(500, message=str(e))
        return tag


@blp.route("/item/<int:item_id>/tag/<int:tag_id>")
class LinkTagsToItem(MethodView):

    @blp.response(201, TagSchema)
    def post(self, item_id, tag_id):
        item = ItemModel.query.get_or_404(item_id)
        tag = TagModel.query.get_or_404(tag_id)

        if item.store.id != tag.store.id:
            abort(400, message="Make sure item and tag belong to the same store before linking.")
        if tag not in item.tags:
            item.tags.append(tag)
        else:
            abort(400, message="Tag already exists for item.")
        try:
            db.session.add(item)
            db.session.commit()
        except SQLAlchemyError:
            abort(500, message="An error occured while inserting the tag.")

        return tag


    @blp.response(200, TagAndItemSchema)
    def delete(self, item_id, tag_id):
        item = ItemModel.query.get_or_404(item_id)
        tag = TagModel.query.get_or_404(tag_id)

        if item.store.id != tag.store.id:
            abort(400, message="Make sure item and tag belong to the same store before linking.")

        item.tags.remove(tag)
        try:
            db.session.add(item)
            db.session.commit()
        except SQLAlchemyError as e:
            abort(500, message=str(e))

        return {"message": "Item removed from tag", "item": item, "tag": tag}



@blp.route("/tag/<int:tag_id>")
class Tag(MethodView):

    @blp.response(200, TagSchema)
    def get(self, tag_id):
        tag = TagModel.query.get_or_404(tag_id)
        return tag


    @blp.response(202, description="Deletes a tag if no item is tagged with it.", example={"message": "Tag deleted."})
    @blp.alt_response(404, description="Tag not found.")
    @blp.alt_response(400, description="Returned if the tag is assigned to one or more items. In this case, the tag is not deleted.")
    def delete(self, tag_id):
        tag = TagModel.query.get_or_404(tag_id)

        if not tag.items:
            try:
                db.session.delete(tag)
                db.session.commit()
                return {"message": "Tag deleted."}
            except SQLAlchemyError as e:
                abort(500, message=str(e))

        abort(400, message="Could not delete tag. Make sure tag is not associated with any items, then try again.")
