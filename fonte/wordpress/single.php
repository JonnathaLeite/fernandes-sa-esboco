<?php
/**
 * Artigo do blog.
 *
 * @package FernandesSa
 */

get_header();
while ( have_posts() ) :
	the_post();
	?>
<main id="conteudo">
	{{ capa }}
	{{ artigo }}
</main>
	<?php
endwhile;
get_footer();
